import type {
  IPrimitivePaneRenderer,
  IPrimitivePaneView,
  ISeriesPrimitive,
  ISeriesPrimitiveAxisView,
  Logical,
  SeriesAttachedParameter,
} from "lightweight-charts";
import { displayMoney, displaySignedPercent } from "@/shared/lib/utils/display";
import {
  FIBONACCI_LEVELS,
  channelParallel,
  fibonacciPrice,
  measureRuler,
  segmentsOf,
  type EditorDrawing,
  type Pixel,
} from "./chart-drawing";

/** As cores do tema que os desenhos usam, já resolvidas para o canvas. */
type DrawingColors = {
  stroke: string;
  label: string;
  labelText: string;
  up: string;
  down: string;
};

/** O que o desenho precisa do gráfico: os pregões do histórico e onde a série começa nele. */
export type DrawingEnv = {
  /** Os pregões do histórico inteiro, na ordem do índice dos pontos */
  days: string[];
  /** O índice, no histórico, do primeiro pregão que a série mostra */
  offset: number;
  colors: DrawingColors;
};

const FONT = "12px -apple-system, BlinkMacSystemFont, 'Trebuchet MS', Roboto, Ubuntu, sans-serif";
const HANDLE_RADIUS = 5;

type DrawContext = Parameters<
  Parameters<Parameters<IPrimitivePaneRenderer["draw"]>[0]["useMediaCoordinateSpace"]>[0]
>[0]["context"];

/** Um desenho sobre o painel de preço: tendência, horizontal, canal, retângulo, Fibonacci, texto ou régua. */
export class DrawingPrimitive implements ISeriesPrimitive {
  highlighted = false;
  drawing: EditorDrawing;
  private env: DrawingEnv;
  private host: SeriesAttachedParameter | null = null;

  constructor(drawing: EditorDrawing, env: DrawingEnv) {
    this.drawing = drawing;
    this.env = env;
  }

  attached(host: SeriesAttachedParameter) {
    this.host = host;
    this.update();
  }

  detached() {
    this.host = null;
  }

  update() {
    this.host?.requestUpdate();
  }

  setEnv(env: DrawingEnv) {
    this.env = env;
    this.update();
  }

  /** Os pontos do desenho em pixels do painel; `null` enquanto o gráfico não os resolve. */
  pixels(): Pixel[] | null {
    const host = this.host;
    if (!host) return null;
    const pixels: Pixel[] = [];
    for (const { index, price } of this.drawing.points) {
      const x = host.chart.timeScale().logicalToCoordinate((index - this.env.offset) as Logical);
      const y = host.series.priceToCoordinate(price);
      if (x === null || y === null) return null;
      pixels.push({ x, y });
    }
    return pixels;
  }

  width(): number {
    return this.host?.chart.timeScale().width() ?? 0;
  }

  /** Os traços do desenho, para pintar e para acertar o clique. */
  segments() {
    const pixels = this.pixels();
    return pixels ? segmentsOf(this.drawing.kind, pixels, this.width()) : [];
  }

  private readonly renderer: IPrimitivePaneRenderer = {
    draw: (target) =>
      target.useMediaCoordinateSpace(({ context }) => {
        const pixels = this.pixels();
        if (!pixels?.length) return;
        this.paint(context, pixels);
      }),
  };

  private readonly views: IPrimitivePaneView[] = [{ zOrder: () => "top", renderer: () => this.renderer }];

  paneViews() {
    return this.views;
  }

  private paint(context: DrawContext, pixels: Pixel[]) {
    const { kind, points, text } = this.drawing;
    const { colors } = this.env;
    const color = kind === "ruler" ? this.rulerColor() : colors.stroke;
    context.strokeStyle = color;
    context.lineWidth = 1.5;
    context.font = FONT;
    context.textBaseline = "middle";

    if (kind === "channel" && pixels.length === 3) {
      const [a, b] = pixels as [Pixel, Pixel, Pixel];
      const [a2, b2] = channelParallel(pixels as [Pixel, Pixel, Pixel]);
      context.globalAlpha = 0.1;
      context.fillStyle = color;
      context.beginPath();
      context.moveTo(a.x, a.y);
      context.lineTo(b.x, b.y);
      context.lineTo(b2.x, b2.y);
      context.lineTo(a2.x, a2.y);
      context.closePath();
      context.fill();
      context.globalAlpha = 1;
    }
    if (kind === "rectangle" && pixels.length === 2) {
      const [a, b] = pixels as [Pixel, Pixel];
      context.globalAlpha = 0.12;
      context.fillStyle = color;
      context.fillRect(Math.min(a.x, b.x), Math.min(a.y, b.y), Math.abs(b.x - a.x), Math.abs(b.y - a.y));
      context.globalAlpha = 1;
    }

    for (const [a, b] of this.segments()) {
      context.beginPath();
      context.moveTo(a.x, a.y);
      context.lineTo(b.x, b.y);
      context.stroke();
    }

    if (kind === "fibonacci" && pixels.length === 2 && points.length === 2) {
      const [first, second] = pixels as [Pixel, Pixel];
      const [startPoint, endPoint] = points as [(typeof points)[number], (typeof points)[number]];
      context.fillStyle = color;
      context.textBaseline = "bottom";
      for (const level of FIBONACCI_LEVELS) {
        const price = fibonacciPrice(startPoint, endPoint, level);
        context.fillText(
          `${displayMoney(price)} (${(level * 100).toFixed(1).replace(".", ",")}%)`,
          6,
          second.y + (first.y - second.y) * level - 2,
        );
      }
    }
    if (kind === "text" && text) this.paintLabel(context, text, pixels[0] as Pixel, 8);
    if (kind === "ruler" && pixels.length === 2) {
      const [from, to] = points as [(typeof points)[number], (typeof points)[number]];
      const { changePct, sessions } = measureRuler(from, to);
      const end = pixels[1] as Pixel;
      this.paintLabel(context, `${displaySignedPercent(changePct / 100)} · ${sessions} pregões`, end, 12, color);
    }

    if (!this.highlighted) return;
    context.fillStyle = colors.label;
    for (const { x, y } of pixels) {
      context.beginPath();
      context.arc(x, y, HANDLE_RADIUS, 0, Math.PI * 2);
      context.fill();
      context.stroke();
    }
  }

  private rulerColor() {
    const [from, to] = this.drawing.points;
    const { colors } = this.env;
    return from && to && to.price < from.price ? colors.down : colors.up;
  }

  private paintLabel(context: DrawContext, text: string, at: Pixel, gap: number, border = this.env.colors.stroke) {
    const { colors } = this.env;
    const width = context.measureText(text).width + 12;
    const left = at.x + gap;
    context.globalAlpha = 0.92;
    context.fillStyle = colors.label;
    context.beginPath();
    context.roundRect(left, at.y - 10, width, 20, 5);
    context.fill();
    context.globalAlpha = 1;
    context.strokeStyle = border;
    context.lineWidth = 1;
    context.stroke();
    context.fillStyle = colors.labelText;
    context.textBaseline = "middle";
    context.fillText(text, left + 6, at.y);
  }

  /** O preço de cada ponto aparece no eixo enquanto o desenho está em destaque. */
  priceAxisViews(): ISeriesPrimitiveAxisView[] {
    return this.axisViews((point, pixel) => ({ coordinate: pixel.y, text: displayMoney(point.price) }));
  }

  /** A data de cada ponto aparece no eixo de tempo enquanto o desenho está em destaque. */
  timeAxisViews(): ISeriesPrimitiveAxisView[] {
    return this.axisViews((point, pixel) => ({ coordinate: pixel.x, text: this.env.days[point.index] ?? "" }));
  }

  private axisViews(
    read: (point: EditorDrawing["points"][number], pixel: Pixel) => { coordinate: number; text: string },
  ) {
    const pixels = this.pixels();
    if (!pixels || !this.highlighted || this.drawing.kind === "ruler") return [];
    const { colors } = this.env;
    return this.drawing.points.map((point, i): ISeriesPrimitiveAxisView => {
      const { coordinate, text } = read(point, pixels[i] as Pixel);
      return {
        coordinate: () => coordinate,
        text: () => text,
        textColor: () => colors.labelText,
        backColor: () => colors.stroke,
        visible: () => text !== "",
      };
    });
  }
}
