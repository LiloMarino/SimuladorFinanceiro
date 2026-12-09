import type { IChartApi, ISeriesApi, SeriesType } from "lightweight-charts";
import type { StockCandle } from "@/types";
import {
  POINTS_PER_TOOL,
  clampIndex,
  hitTest,
  snapToCandle,
  translate,
  type Anchor,
  type EditorDrawing,
  type Grip,
  type Pixel,
  type ToolKind,
} from "./chart-drawing";
import { DrawingPrimitive, type DrawingEnv } from "./chart-drawing-primitive";

/** A tecla veio de um campo de texto: ela pertence ao campo, não ao gráfico. */
export const isTypingEvent = (event: KeyboardEvent) =>
  event.target instanceof HTMLElement &&
  (event.target.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(event.target.tagName));

/** O tamanho máximo do texto de uma anotação; o servidor aceita até aqui. */
export const MAX_TEXT_LENGTH = 200;

/** Pedido de texto: `at` é o ponto, em pixels do gráfico, onde a anotação nasce; `done` recebe o texto ou `null` ao desistir. */
export type TextRequest = { at: Pixel; done: (text: string | null) => void };

export type DrawingEditorOptions = {
  container: HTMLElement;
  chart: IChartApi;
  series: ISeriesApi<SeriesType>;
  env: DrawingEnv;
  candleAt: (index: number) => Pick<StockCandle, "open" | "high" | "low" | "close"> | undefined;
  magnet: () => boolean;
  /** Recebe a lista completa a cada desenho concluído, movido ou apagado */
  onChange: (drawings: EditorDrawing[]) => void;
  /** A ferramenta armada mudou; `null` quando nenhuma está armada */
  onToolChange: (tool: ToolKind | null) => void;
  onTextRequest: (request: TextRequest) => void;
};

export type DrawingEditor = {
  /** Troca os desenhos pelos da lista; durante um gesto a lista em tela vale */
  load: (drawings: EditorDrawing[]) => void;
  start: (tool: ToolKind) => void;
  /** Desarma a ferramenta e desfaz o gesto em andamento */
  cancel: () => void;
  clear: () => void;
  setEnv: (env: DrawingEnv) => void;
  dispose: () => void;
};

type Drag = { primitive: DrawingPrimitive; grip: Grip; start: Anchor; points: Anchor[]; moved: boolean };

/** Criar, destacar, selecionar, arrastar e apagar os desenhos do painel de preço. */
export function createDrawingEditor(options: DrawingEditorOptions): DrawingEditor {
  const { container, chart, series, candleAt, magnet, onChange, onToolChange, onTextRequest } = options;
  let env = options.env;
  let saved: DrawingPrimitive[] = [];
  let tool: ToolKind | null = null;
  let pending: { primitive: DrawingPrimitive; filled: number } | null = null;
  let ruler: DrawingPrimitive | null = null;
  let awaitingText = false;
  let selected: DrawingPrimitive | null = null;
  let hovered: DrawingPrimitive | null = null;
  let drag: Drag | null = null;

  const attach = (drawing: EditorDrawing) => {
    const primitive = new DrawingPrimitive(drawing, env);
    series.attachPrimitive(primitive);
    return primitive;
  };

  const pixelOf = (event: MouseEvent): Pixel => {
    const box = container.getBoundingClientRect();
    return { x: event.clientX - box.left, y: event.clientY - box.top };
  };

  // Só o painel de preço recebe desenho: o eixo de preço e os painéis dos indicadores ficam de fora
  const inPricePane = ({ x, y }: Pixel) =>
    x >= 0 && x <= chart.timeScale().width() && y >= 0 && y <= chart.paneSize(0).height;

  const anchorOf = ({ x, y }: Pixel, snap = true): Anchor | null => {
    const logical = chart.timeScale().coordinateToLogical(x);
    const raw = series.coordinateToPrice(y);
    if (logical === null || raw === null) return null;
    const index = clampIndex(env.days, logical + env.offset);
    const candle = snap && magnet() ? candleAt(index) : undefined;
    return { index, price: candle ? snapToCandle(candle, raw) : raw };
  };

  const find = (pixel: Pixel): { primitive: DrawingPrimitive; grip: Grip } | null => {
    for (const primitive of [...saved].reverse()) {
      const pixels = primitive.pixels();
      if (!pixels) continue;
      const grip = hitTest(primitive.drawing.kind, pixels, primitive.width(), pixel);
      if (grip !== null) return { primitive, grip };
    }
    return null;
  };

  const setCursor = (state: "armed" | "over" | "") => {
    container.dataset.drawing = state;
  };

  const highlight = () => {
    for (const primitive of saved) {
      primitive.highlighted = primitive === selected || primitive === hovered;
      primitive.update();
    }
    if (pending) {
      pending.primitive.highlighted = true;
      pending.primitive.update();
    }
  };

  // Enquanto se desenha ou arrasta, o gesto é do desenho: o gráfico não rola nem dá zoom
  const lockChart = (locked: boolean) => chart.applyOptions({ handleScroll: !locked, handleScale: !locked });

  const commit = () =>
    onChange(saved.map(({ drawing }) => ({ ...drawing, points: drawing.points.map((point) => ({ ...point })) })));

  const setTool = (next: ToolKind | null) => {
    tool = next;
    setCursor(next ? "armed" : "");
    onToolChange(next);
  };

  const dismissRuler = () => {
    if (!ruler) return false;
    series.detachPrimitive(ruler);
    ruler = null;
    return true;
  };

  const discardPending = () => {
    if (!pending) return;
    series.detachPrimitive(pending.primitive);
    pending = null;
  };

  const remove = (primitive: DrawingPrimitive) => {
    series.detachPrimitive(primitive);
    saved = saved.filter((item) => item !== primitive);
    if (selected === primitive) selected = null;
    if (hovered === primitive) hovered = null;
    commit();
  };

  const finish = () => {
    if (!pending) return;
    const { primitive } = pending;
    pending = null;
    setTool(null);
    lockChart(false);
    if (primitive.drawing.kind === "ruler") {
      primitive.highlighted = false;
      primitive.update();
      ruler = primitive;
      return;
    }
    saved.push(primitive);
    selected = primitive;
    commit();
  };

  // O mousedown do clique que abre o pedido de texto para no container, antes de chegar ao
  // gráfico: a lightweight-charts tira o foco do elemento ativo no mousedown do painel, e o
  // campo recém-montado é o elemento ativo
  const keepFocusOnMouseDown = (event: MouseEvent) => {
    event.preventDefault();
    event.stopPropagation();
  };
  const releaseFocusGuard = () => container.removeEventListener("mousedown", keepFocusOnMouseDown, true);

  const askText = (pixel: Pixel, anchor: Anchor) => {
    awaitingText = true;
    setTool(null);
    container.addEventListener("mousedown", keepFocusOnMouseDown, { capture: true, once: true });
    onTextRequest({
      at: pixel,
      done: (text) => {
        awaitingText = false;
        releaseFocusGuard();
        lockChart(false);
        const clean = text?.trim().slice(0, MAX_TEXT_LENGTH);
        if (!clean) return;
        const primitive = attach({ kind: "text", points: [anchor], text: clean });
        saved.push(primitive);
        selected = primitive;
        highlight();
        commit();
      },
    });
  };

  const begin = (kind: ToolKind, anchor: Anchor, pixel: Pixel) => {
    if (kind === "text") return askText(pixel, anchor);
    const points = Array.from({ length: POINTS_PER_TOOL[kind] }, () => anchor);
    pending = { primitive: attach({ kind, points, text: null }), filled: 1 };
    if (points.length === 1) finish();
  };

  const advance = (anchor: Anchor) => {
    if (!pending) return;
    const { points } = pending.primitive.drawing;
    for (let i = pending.filled; i < points.length; i++) points[i] = anchor;
    pending.filled += 1;
    if (pending.filled >= points.length) finish();
    else pending.primitive.update();
  };

  const cancel = () => {
    if (drag) {
      drag.primitive.drawing.points = drag.points;
      drag.primitive.update();
      drag = null;
    }
    discardPending();
    dismissRuler();
    selected = null;
    if (!awaitingText) lockChart(false);
    setTool(null);
    highlight();
  };

  // Em captura: a trava vale antes de o gráfico começar a rolar
  const onPointerDown = (event: PointerEvent) => {
    if (event.button !== 0 || awaitingText) return;
    const pixel = pixelOf(event);
    if (!inPricePane(pixel)) return;
    const hadRuler = dismissRuler();
    if (hadRuler && !tool && !pending) return;
    const anchor = anchorOf(pixel);
    if (!anchor) return;
    if (pending) {
      advance(anchor);
    } else if (tool) {
      begin(tool, anchor, pixel);
    } else {
      const found = find(pixel);
      selected = found?.primitive ?? null;
      if (found) {
        drag = {
          primitive: found.primitive,
          grip: found.grip,
          start: anchorOf(pixel, false) ?? anchor,
          points: found.primitive.drawing.points.map((point) => ({ ...point })),
          moved: false,
        };
        lockChart(true);
      }
    }
    highlight();
  };

  const onPointerMove = (event: PointerEvent) => {
    const pixel = pixelOf(event);
    if (pending) {
      const anchor = anchorOf(pixel);
      if (!anchor) return;
      const { points } = pending.primitive.drawing;
      for (let i = pending.filled; i < points.length; i++) points[i] = anchor;
      pending.primitive.update();
      return;
    }
    if (drag) {
      const { primitive, grip, start, points } = drag;
      const anchor = anchorOf(pixel, grip !== "body");
      if (!anchor) return;
      const next = grip === "body" ? translate(points, start, anchor) : points.map((p, i) => (i === grip ? anchor : p));
      if (next.some((point) => point.index < 0 || point.index >= env.days.length)) return;
      primitive.drawing.points = next;
      drag.moved = true;
      primitive.update();
      return;
    }
    if (tool || awaitingText) return;
    const found = (inPricePane(pixel) ? find(pixel)?.primitive : null) ?? null;
    if (found !== hovered) {
      hovered = found;
      highlight();
    }
    setCursor(hovered ? "over" : "");
  };

  const onPointerUp = () => {
    if (!drag) return;
    const { moved } = drag;
    drag = null;
    lockChart(false);
    if (moved) commit();
  };

  const onContextMenu = (event: MouseEvent) => {
    const pixel = pixelOf(event);
    const found = inPricePane(pixel) ? find(pixel) : null;
    if (!found) return;
    event.preventDefault();
    remove(found.primitive);
    highlight();
  };

  // Em captura: o Esc que cancela um gesto não chega ao diálogo que o fecharia
  const onKeyDown = (event: KeyboardEvent) => {
    if (isTypingEvent(event)) return;
    if (event.key === "Escape") {
      if (!tool && !pending && !ruler && !selected && !drag) return;
      event.stopPropagation();
      cancel();
      return;
    }
    if ((event.key === "Delete" || event.key === "Backspace") && selected && !drag) {
      event.preventDefault();
      remove(selected);
      highlight();
    }
  };

  container.addEventListener("pointerdown", onPointerDown, true);
  container.addEventListener("contextmenu", onContextMenu);
  window.addEventListener("pointermove", onPointerMove);
  window.addEventListener("pointerup", onPointerUp);
  window.addEventListener("keydown", onKeyDown, true);

  return {
    load(drawings) {
      if (pending || drag || awaitingText) return;
      if (JSON.stringify(drawings) === JSON.stringify(saved.map((primitive) => primitive.drawing))) return;
      for (const primitive of saved) series.detachPrimitive(primitive);
      selected = null;
      hovered = null;
      saved = drawings.map(attach);
    },
    start(next) {
      discardPending();
      dismissRuler();
      selected = null;
      setTool(next);
      lockChart(true);
      highlight();
    },
    cancel,
    clear() {
      for (const primitive of saved) series.detachPrimitive(primitive);
      saved = [];
      selected = null;
      hovered = null;
      commit();
    },
    setEnv(next) {
      env = next;
      for (const primitive of [...saved, ...(pending ? [pending.primitive] : []), ...(ruler ? [ruler] : [])]) {
        primitive.setEnv(next);
      }
    },
    dispose() {
      container.removeEventListener("pointerdown", onPointerDown, true);
      releaseFocusGuard();
      container.removeEventListener("contextmenu", onContextMenu);
      window.removeEventListener("pointermove", onPointerMove);
      window.removeEventListener("pointerup", onPointerUp);
      window.removeEventListener("keydown", onKeyDown, true);
      setCursor("");
    },
  };
}
