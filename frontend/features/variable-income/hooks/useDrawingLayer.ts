import { useEffect, useMemo, useRef, type RefObject } from "react";
import type { IChartApi, ISeriesApi, SeriesType } from "lightweight-charts";
import type { ChartDrawing, StockCandle } from "@/types";
import { fromApi, toApi, type Anchor, type EditorDrawing, type ToolKind } from "../lib/chart-drawing";
import { createDrawingEditor, type DrawingEditor, type TextRequest } from "../lib/chart-drawing-editor";
import type { DrawingEnv } from "../lib/chart-drawing-primitive";
import { useSaveChartDrawings } from "./mutations/useSaveChartDrawings";
import { useChartDrawings } from "./queries/useChartDrawings";

type DrawingLayerParams = {
  ticker: string;
  enabled: boolean;
  chart: RefObject<IChartApi | null>;
  series: () => ISeriesApi<SeriesType> | null;
  container: RefObject<HTMLElement | null>;
  /** Muda quando o gráfico é recriado: a camada se liga ao gráfico novo */
  chartKey: string;
  /** O histórico inteiro; o índice de cada ponto do desenho vale nele */
  history: StockCandle[];
  days: string[];
  /** O índice, no histórico, do primeiro pregão que o gráfico mostra */
  offset: number;
  magnet: boolean;
  onToolChange: (tool: ToolKind | null) => void;
  onTextRequest: (request: TextRequest) => void;
};

const readColors = (): DrawingEnv["colors"] => {
  const styles = getComputedStyle(document.documentElement);
  const color = (token: string) => styles.getPropertyValue(token).trim();
  return {
    stroke: color("--drawing-canvas"),
    label: color("--card"),
    labelText: color("--foreground"),
    up: color("--candle-up"),
    down: color("--candle-down"),
  };
};

/**
 * Liga os desenhos do jogador ao gráfico que está no ar e grava a lista a cada desenho concluído,
 * movido ou apagado. Este efeito vem depois do que cria o gráfico; quando `chartKey` muda o
 * gráfico foi recriado e o editor nasce de novo a partir dos desenhos da query.
 */
export function useDrawingLayer({
  ticker,
  enabled,
  chart,
  series,
  container,
  chartKey,
  history,
  days,
  offset,
  magnet,
  onToolChange,
  onTextRequest,
}: DrawingLayerParams) {
  const editor = useRef<DrawingEditor | null>(null);
  const { data } = useChartDrawings(ticker, enabled);
  const { mutate: save } = useSaveChartDrawings(ticker);

  // O editor lê sempre o valor mais novo: ele vive mais que um render
  const latest = useRef({ days, history, magnet, onToolChange, onTextRequest, save });
  useEffect(() => {
    latest.current = { days, history, magnet, onToolChange, onTextRequest, save };
  });

  useEffect(() => {
    const target = chart.current;
    const price = series();
    const element = container.current;
    if (!enabled || !target || !price || !element) return;

    const created = createDrawingEditor({
      container: element,
      chart: target,
      series: price,
      env: { days: latest.current.days, offset, colors: readColors() },
      candleAt: (index) => latest.current.history[index],
      magnet: () => latest.current.magnet,
      onChange: (drawings: EditorDrawing[]) => {
        const { days: current, save: persist } = latest.current;
        const kept = drawings.map((drawing) => toApi(drawing, current)).filter((item): item is ChartDrawing => !!item);
        persist({ drawings: kept });
      },
      onToolChange: (tool) => latest.current.onToolChange(tool),
      onTextRequest: (request) => latest.current.onTextRequest(request),
    });
    editor.current = created;

    return () => {
      created.dispose();
      editor.current = null;
      latest.current.onToolChange(null);
    };
    // O editor nasce com o gráfico: `days` e `offset` seguem pelos efeitos abaixo, e os desenhos chegam pelo seguinte
    // oxlint-disable-next-line react-hooks/exhaustive-deps
  }, [enabled, chartKey]);

  // Os desenhos salvos chegam ao gráfico; o que o editor já mostra não é refeito
  useEffect(() => {
    if (!data) return;
    editor.current?.load(data.drawings.map((drawing) => fromApi(drawing, days)));
  }, [data, days, chartKey]);

  useEffect(() => {
    editor.current?.setEnv({ days, offset, colors: readColors() });
  }, [days, offset, chartKey]);

  // Os pares de pontos dos Fibonacci salvos: os rótulos deles ocupam a esquerda do gráfico
  const fibonacci = useMemo(
    () =>
      (data?.drawings ?? [])
        .map((drawing) => fromApi(drawing, days))
        .flatMap(({ kind, points }): Array<[Anchor, Anchor]> =>
          kind === "fibonacci" && points[0] && points[1] ? [[points[0], points[1]]] : [],
        ),
    [data, days],
  );

  return {
    count: data?.drawings.length ?? 0,
    fibonacci,
    start: (tool: ToolKind) => editor.current?.start(tool),
    cancel: () => editor.current?.cancel(),
    clear: () => editor.current?.clear(),
  };
}
