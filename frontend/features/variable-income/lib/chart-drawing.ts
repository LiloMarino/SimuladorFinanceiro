import type { ChartDrawing, DrawingKind, StockCandle } from "@/types";

/** O ponto de um desenho em quem lê o gráfico: o índice do pregão no histórico inteiro e o preço. */
export type Anchor = { index: number; price: number };
export type Pixel = { x: number; y: number };
export type Segment = [Pixel, Pixel];

/** O que a barra de ferramentas cria: os tipos salvos e a régua, que só existe até o próximo clique. */
export type ToolKind = DrawingKind | "ruler";

/** Um desenho no editor; `text` só existe no tipo texto. */
export type EditorDrawing = { kind: ToolKind; points: Anchor[]; text: string | null };

/** A parte pega pelo cursor: o índice do ponto ou o corpo inteiro do desenho. */
export type Grip = number | "body";

/** A distância, em pixels, em que o cursor pega um ponto ou uma linha. */
const REACH = 6;

export const POINTS_PER_TOOL: Record<ToolKind, number> = {
  trend: 2,
  horizontal: 1,
  channel: 3,
  rectangle: 2,
  fibonacci: 2,
  text: 1,
  ruler: 2,
};

export const FIBONACCI_LEVELS = [1, 0.786, 0.618, 0.5, 0.382, 0.236, 0] as const;

/** O preço do nível: 0 é o segundo ponto e 1, o primeiro. */
export function fibonacciPrice(first: Anchor, second: Anchor, level: number): number {
  return second.price + (first.price - second.price) * level;
}

/** A distância de um ponto ao segmento, em pixels. */
export function distanceToSegment(point: Pixel, [a, b]: Segment): number {
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  const length = dx * dx + dy * dy;
  const t = length === 0 ? 0 : Math.max(0, Math.min(1, ((point.x - a.x) * dx + (point.y - a.y) * dy) / length));
  return Math.hypot(point.x - a.x - t * dx, point.y - a.y - t * dy);
}

/** O segundo traço do canal: paralelo ao primeiro e passando pelo terceiro ponto. */
export function channelParallel([a, b, c]: [Pixel, Pixel, Pixel]): Segment {
  const slope = b.x === a.x ? 0 : (b.y - a.y) / (b.x - a.x);
  const shift = c.y - (a.y + slope * (c.x - a.x));
  return [
    { x: a.x, y: a.y + shift },
    { x: b.x, y: b.y + shift },
  ];
}

/** Os traços do desenho em pixels: servem para pintar e para acertar o clique. `width` é a largura do painel. */
export function segmentsOf(kind: ToolKind, pixels: Pixel[], width: number): Segment[] {
  const [a, b, c] = pixels;
  if (!a) return [];
  switch (kind) {
    case "trend":
    case "ruler":
      return b ? [[a, b]] : [];
    case "horizontal":
      return [
        [
          { x: 0, y: a.y },
          { x: width, y: a.y },
        ],
      ];
    case "channel":
      if (!b) return [];
      return c ? [[a, b], channelParallel([a, b, c])] : [[a, b]];
    case "rectangle": {
      if (!b) return [];
      const corners: Pixel[] = [a, { x: b.x, y: a.y }, b, { x: a.x, y: b.y }];
      return corners.map((corner, i): Segment => [corner, corners[(i + 1) % 4] as Pixel]);
    }
    case "fibonacci": {
      if (!b) return [];
      return FIBONACCI_LEVELS.map((level): Segment => {
        const y = b.y + (a.y - b.y) * level;
        return [
          { x: 0, y },
          { x: width, y },
        ];
      });
    }
    case "text":
      return [];
  }
}

const insideRectangle = (point: Pixel, [a, b]: [Pixel, Pixel]) =>
  point.x >= Math.min(a.x, b.x) &&
  point.x <= Math.max(a.x, b.x) &&
  point.y >= Math.min(a.y, b.y) &&
  point.y <= Math.max(a.y, b.y);

/** O que o cursor pega no desenho: uma ponta, o corpo, ou nada. As pontas têm prioridade sobre o corpo. */
export function hitTest(kind: ToolKind, pixels: Pixel[], width: number, point: Pixel, reach = REACH): Grip | null {
  const end = pixels.findIndex((p) => Math.hypot(p.x - point.x, p.y - point.y) <= reach);
  if (end >= 0) return kind === "text" ? "body" : end;
  if (segmentsOf(kind, pixels, width).some((segment) => distanceToSegment(point, segment) <= reach)) return "body";
  const [a, b] = pixels;
  if (kind === "rectangle" && a && b && insideRectangle(point, [a, b])) return "body";
  return null;
}

/** Com o ímã ligado o preço gruda no valor da vela (abertura, máxima, mínima ou fechamento) mais próximo. */
export function snapToCandle(candle: Pick<StockCandle, "open" | "high" | "low" | "close">, price: number): number {
  const values = [candle.open, candle.high, candle.low, candle.close];
  return values.reduce((best, value) => (Math.abs(value - price) < Math.abs(best - price) ? value : best));
}

/** A variação em % de `from` até `to` e quantos pregões separam os dois pontos. */
export function measureRuler(from: Anchor, to: Anchor): { changePct: number; sessions: number } {
  return {
    changePct: from.price === 0 ? 0 : ((to.price - from.price) / from.price) * 100,
    sessions: Math.abs(to.index - from.index),
  };
}

/** O pregão do índice; `null` fora do histórico. */
const dayOfIndex = (days: string[], index: number): string | null => days[index] ?? null;

/** O índice do pregão da data; numa data que não é pregão vale o primeiro pregão depois dela, e depois do fim, o último. */
export function indexOfDay(days: string[], day: string): number {
  let low = 0;
  let high = days.length;
  while (low < high) {
    const middle = (low + high) >> 1;
    if ((days[middle] as string) < day) low = middle + 1;
    else high = middle;
  }
  return Math.min(low, Math.max(days.length - 1, 0));
}

/** Mantém o índice dentro do histórico: só há pregão onde há dia. */
export const clampIndex = (days: string[], index: number): number =>
  Math.min(Math.max(Math.round(index), 0), Math.max(days.length - 1, 0));

/** Do desenho salvo para o editor: cada data vira o índice do pregão. */
export function fromApi(drawing: ChartDrawing, days: string[]): EditorDrawing {
  return {
    kind: drawing.kind,
    points: drawing.points.map(({ date, price }) => ({ index: indexOfDay(days, date), price })),
    text: drawing.text,
  };
}

/** Do editor para o que se salva: cada índice vira a data do pregão; a régua não se salva. */
export function toApi(drawing: EditorDrawing, days: string[]): ChartDrawing | null {
  if (drawing.kind === "ruler") return null;
  const points = drawing.points.map(({ index, price }) => ({ date: dayOfIndex(days, index), price }));
  if (points.some((point) => point.date === null)) return null;
  return {
    kind: drawing.kind,
    points: points as ChartDrawing["points"],
    text: drawing.kind === "text" ? drawing.text : null,
  };
}

/** Desloca todos os pontos do desenho: arrastar o corpo move o desenho inteiro. */
export function translate(points: Anchor[], from: Anchor, to: Anchor): Anchor[] {
  return points.map((point) => ({
    index: point.index + to.index - from.index,
    price: point.price + to.price - from.price,
  }));
}
