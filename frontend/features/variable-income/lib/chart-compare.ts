import type { IbovespaPoint, StockCandle } from "@/types";

/** O valor que escolhe o Ibovespa no lugar de um ativo na comparação. */
export const IBOVESPA_TARGET = "__ibovespa__";

/** A série comparada: um valor por dia. */
export type ComparePoint = { time: string; value: number };

/** Acrescenta o ponto do pregão; um aviso atrasado não regride a série. */
export function mergeIbovespaPoint(current: IbovespaPoint[] | undefined, point: IbovespaPoint): IbovespaPoint[] | null {
  if (!current) return null;
  const last = current[current.length - 1];
  if (last && point.date < last.date) return current;
  if (last?.date === point.date) return [...current.slice(0, -1), point];
  return [...current, point];
}

/** O fechamento do outro ativo, um valor por pregão. */
export const closesOf = (history: StockCandle[]): ComparePoint[] =>
  history.map((candle) => ({ time: candle.price_date.slice(0, 10), value: candle.close }));

export const ibovespaOf = (points: IbovespaPoint[]): ComparePoint[] =>
  points.map((point) => ({ time: point.date, value: point.value }));

/** Deixa na série só os dias em que o ativo principal tem pregão: os dois lados dividem o mesmo eixo de tempo. */
export function alignToDays(series: ComparePoint[], days: string[]): ComparePoint[] {
  const known = new Set(days);
  return series.filter((point) => known.has(point.time));
}

export type ScaleState = { logPreferred: boolean; comparing: boolean };

export type ScaleChoice = "normal" | "log" | "percentage";

/** A comparação usa a escala em %; sem ela vale a preferência pelo log. */
export function scaleChoice({ logPreferred, comparing }: ScaleState): ScaleChoice {
  if (comparing) return "percentage";
  return logPreferred ? "log" : "normal";
}

/** O botão do log: aceso só quando o log vale de fato, e travado durante a comparação. */
export function logButton({ logPreferred, comparing }: ScaleState): { pressed: boolean; locked: boolean } {
  return { pressed: logPreferred && !comparing, locked: comparing };
}
