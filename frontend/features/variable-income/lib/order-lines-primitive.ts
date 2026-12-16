import type {
  AutoscaleInfo,
  IPrimitivePaneRenderer,
  IPrimitivePaneView,
  ISeriesPrimitive,
  ISeriesPrimitiveAxisView,
  SeriesAttachedParameter,
} from "lightweight-charts";
import { displayMoney } from "@/shared/lib/utils/display";
import {
  ORDER_LINE_STROKE,
  autoscaleRangeOf,
  labelOf,
  stackLabels,
  type OrderLine,
  type OrderLineKind,
  type Pin,
} from "./order-lines";

/** As cores do tema que a camada usa, já resolvidas para o canvas. */
export type OrderLineColors = {
  lines: Record<OrderLineKind, string>;
  /** O fundo das etiquetas */
  card: string;
  /** O texto das etiquetas, depois do título */
  text: string;
};

type DrawContext = Parameters<
  Parameters<Parameters<IPrimitivePaneRenderer["draw"]>[0]["useMediaCoordinateSpace"]>[0]
>[0]["context"];

const FONT = "12px -apple-system, BlinkMacSystemFont, 'Trebuchet MS', Roboto, Ubuntu, sans-serif";
const TITLE_FONT = `600 ${FONT}`;
const LABEL_HEIGHT = 20;
const LABEL_LEFT = 8;
// A marca do gráfico ocupa o canto inferior esquerdo: a etiqueta que desce até ali começa depois dela
const LOGO_WIDTH = 36;
const LOGO_HEIGHT = 32;
const LABEL_PADDING = 8;
// Distância mínima entre os centros de duas etiquetas empilhadas
const LABEL_GAP = 24;
// Distância do centro da etiqueta presa à borda do painel
const PIN_INSET = 12;
const CONNECTOR_LENGTH = 22;
const HATCH_STEP = 10;

/** Linha e etiqueta de uma linha no painel: a altura da linha e a da etiqueta, depois de empilhada. */
type Placed = { line: OrderLine; y: number; labelY: number; pin: Pin | null };

/**
 * A camada "Ordens e posição": uma linha por ordem aberta e pela posição, com a etiqueta do
 * preço no eixo e a etiqueta de texto à esquerda, as faixas do preço médio ao alvo e à
 * proteção e a hachura além da chamada de margem. Só desenha: não arrasta e não recebe clique.
 */
export class OrderLinesPrimitive implements ISeriesPrimitive {
  private lines: OrderLine[] = [];
  private todayPrice = 0;
  private host: SeriesAttachedParameter | null = null;
  private axisViews: readonly ISeriesPrimitiveAxisView[] = [];

  private readonly colors: OrderLineColors;

  constructor(colors: OrderLineColors) {
    this.colors = colors;
  }

  // As faixas ficam atrás do preço; as linhas e as etiquetas, por cima
  private readonly views: readonly IPrimitivePaneView[] = [
    { zOrder: () => "bottom", renderer: () => ({ draw: (target) => this.draw(target, "zones") }) },
    { zOrder: () => "top", renderer: () => ({ draw: (target) => this.draw(target, "lines") }) },
  ];

  attached(host: SeriesAttachedParameter) {
    this.host = host;
  }

  detached() {
    this.host = null;
  }

  paneViews() {
    return this.views;
  }

  priceAxisViews() {
    return this.axisViews;
  }

  /** A escala cobre as linhas que estão a até 15% do preço de hoje. */
  autoscaleInfo(): AutoscaleInfo | null {
    const range = autoscaleRangeOf(this.lines, this.todayPrice);
    return range && { priceRange: { minValue: range.min, maxValue: range.max } };
  }

  setLines(lines: OrderLine[], todayPrice: number) {
    this.lines = lines;
    this.todayPrice = todayPrice;
    this.axisViews = lines.map((line) => this.axisViewOf(line));
    this.host?.requestUpdate();
  }

  /** A altura do preço no painel; nula enquanto o gráfico não o resolve. */
  private yOf(price: number) {
    return this.host?.series.priceToCoordinate(price) ?? null;
  }

  private isInside(price: number) {
    const y = this.yOf(price);
    const height = this.host?.chart.paneSize().height ?? 0;
    return y !== null && y >= 0 && y <= height;
  }

  private axisViewOf(line: OrderLine): ISeriesPrimitiveAxisView {
    return {
      coordinate: () => this.yOf(line.price) ?? 0,
      text: () => displayMoney(line.price),
      textColor: () => "#ffffff",
      backColor: () => this.colors.lines[line.kind],
      visible: () => this.isInside(line.price),
    };
  }

  private draw(target: Parameters<IPrimitivePaneRenderer["draw"]>[0], part: "zones" | "lines") {
    if (!this.host || this.lines.length === 0) return;
    target.useMediaCoordinateSpace(({ context: ctx, mediaSize }) => {
      if (part === "zones") this.drawZones(ctx, mediaSize);
      else this.drawLines(ctx, mediaSize);
    });
  }

  /** A altura do preço presa ao painel: o que passa da borda fica nela. */
  private clampedY(price: number, height: number) {
    const y = this.yOf(price);
    return y === null ? null : Math.min(height, Math.max(0, y));
  }

  // Faixa verde do preço médio ao alvo, vermelha ao da proteção e hachura âmbar além da chamada
  private drawZones(ctx: DrawContext, { width, height }: { width: number; height: number }) {
    const average = this.lines.find((line) => line.kind === "average");
    const averageY = average ? this.clampedY(average.price, height) : null;
    if (averageY !== null) {
      for (const line of this.lines) {
        if (line.kind !== "target" && line.kind !== "protection") continue;
        const y = this.clampedY(line.price, height);
        if (y === null) continue;
        ctx.globalAlpha = line.kind === "target" ? 0.08 : 0.07;
        ctx.fillStyle = this.colors.lines[line.kind];
        ctx.fillRect(0, Math.min(averageY, y), width, Math.abs(averageY - y));
      }
    }
    const call = this.lines.find((line) => line.kind === "call");
    if (call?.hatch) {
      const y = this.clampedY(call.price, height);
      if (y !== null) {
        const [top, bottom] = call.hatch === "above" ? [0, y] : [y, height];
        this.hatch(ctx, this.colors.lines.call, width, top, bottom);
      }
    }
    ctx.globalAlpha = 1;
  }

  // Traços a 45°, ancorados no painel: a hachura não escorrega quando a área muda de altura
  private hatch(ctx: DrawContext, color: string, width: number, top: number, bottom: number) {
    if (bottom <= top) return;
    ctx.save();
    ctx.beginPath();
    ctx.rect(0, top, width, bottom - top);
    ctx.clip();
    ctx.fillStyle = color;
    ctx.globalAlpha = 0.07;
    ctx.fillRect(0, top, width, bottom - top);
    ctx.globalAlpha = 0.28;
    ctx.strokeStyle = color;
    ctx.lineWidth = 2;
    const reach = bottom;
    for (let sum = 0; sum < width + reach; sum += HATCH_STEP) {
      ctx.beginPath();
      ctx.moveTo(sum, 0);
      ctx.lineTo(sum - reach, reach);
      ctx.stroke();
    }
    ctx.restore();
  }

  private drawLines(ctx: DrawContext, { width, height }: { width: number; height: number }) {
    ctx.globalAlpha = 1;
    ctx.textBaseline = "middle";
    const placed = this.place(height);

    // A linha só existe dentro da escala; a presa na borda aparece só como etiqueta
    for (const { line, y, pin } of placed) {
      if (pin !== null) continue;
      const stroke = ORDER_LINE_STROKE[line.kind];
      ctx.strokeStyle = this.colors.lines[line.kind];
      ctx.lineWidth = stroke.width;
      ctx.setLineDash(stroke.dash);
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(width, y);
      ctx.stroke();
    }
    ctx.setLineDash([]);
    for (const item of placed) this.drawLabel(ctx, item, height);
  }

  /** Cada linha com a altura da etiqueta: as que se encostam descem, e a fora da escala fica na borda. */
  private place(height: number): Placed[] {
    const items = this.lines.flatMap((line) => {
      const y = this.yOf(line.price);
      if (y === null) return [];
      const pin: Pin | null = y < 0 ? "above" : y > height ? "below" : null;
      const anchored = pin === "above" ? PIN_INSET : pin === "below" ? height - PIN_INSET : y;
      return [{ line, y: anchored, pin }];
    });
    const labelYs = stackLabels(
      items.map((item) => item.y),
      LABEL_GAP,
      PIN_INSET,
      height - PIN_INSET,
    );
    return items.map((item, index) => ({ ...item, labelY: labelYs[index] ?? item.y }));
  }

  private drawLabel(ctx: DrawContext, { line, y, labelY, pin }: Placed, height: number) {
    const left = labelY + LABEL_HEIGHT / 2 > height - LOGO_HEIGHT ? LABEL_LEFT + LOGO_WIDTH : LABEL_LEFT;
    const color = this.colors.lines[line.kind];
    const text = labelOf(line, this.todayPrice, pin);
    const rest = text.rest === "" ? "" : ` · ${text.rest}`;
    ctx.font = TITLE_FONT;
    const titleWidth = ctx.measureText(text.title).width;
    ctx.font = FONT;
    const width = titleWidth + ctx.measureText(rest).width + LABEL_PADDING * 2;

    // O conector leva o olho da etiqueta empilhada até a altura da linha dela
    if (pin === null && Math.abs(labelY - y) > 2) {
      ctx.strokeStyle = color;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(left + width, labelY);
      ctx.lineTo(left + width + CONNECTOR_LENGTH, y);
      ctx.stroke();
    }

    ctx.fillStyle = this.colors.card;
    ctx.strokeStyle = color;
    ctx.lineWidth = 1;
    ctx.setLineDash(pin === null ? [] : [3, 2]);
    ctx.beginPath();
    ctx.roundRect(left, labelY - LABEL_HEIGHT / 2, width, LABEL_HEIGHT, 4);
    ctx.fill();
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.textAlign = "left";
    ctx.font = TITLE_FONT;
    ctx.fillStyle = color;
    ctx.fillText(text.title, left + LABEL_PADDING, labelY);
    ctx.font = FONT;
    ctx.fillStyle = this.colors.text;
    ctx.fillText(rest, left + LABEL_PADDING + titleWidth, labelY);
  }
}
