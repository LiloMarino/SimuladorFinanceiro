import { CLOSES } from "../lib/indicator-examples";

/** Até onde o eixo de 70 pregões vai desenhado para mostrar o pregão `day` (contado de 1). */
export const upTo = (day: number) => (day - 1) / (CLOSES.length - 1);

/** O ponto do fechamento do pregão `day` (contado de 1), para marcar no gráfico do preço. */
export const closeMark = (
  day: number,
  label: string,
  lit: boolean,
  extra: { anchor?: "start" | "middle" | "end"; lift?: number; below?: boolean } = {},
) => ({
  x: day - 1,
  value: CLOSES[day - 1] ?? 0,
  label,
  lit,
  ...extra,
});
