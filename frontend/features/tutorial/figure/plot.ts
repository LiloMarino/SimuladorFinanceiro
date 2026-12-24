import { useTransform, type MotionValue } from "motion/react";

/** Ponto de um gráfico SVG de viewBox 0..100, em % da largura e da altura. */
export type Point = readonly [number, number];

/** Linha do SVG por uma lista de pontos. */
export function pathOf(points: readonly Point[]) {
  return points.map(([x, y], index) => `${index === 0 ? "M" : "L"}${x.toFixed(2)},${y.toFixed(2)}`).join(" ");
}

/** Pontos de uma função do `from` ao `to`, espaçados por `steps`, já na escala do gráfico. */
export function sample(
  valueAt: (at: number) => number,
  from: number,
  to: number,
  steps: number,
  scale: { x: (at: number) => number; y: (value: number) => number },
): Point[] {
  return Array.from({ length: steps + 1 }, (_, index) => {
    const at = from + ((to - from) * index) / steps;
    return [scale.x(at), scale.y(valueAt(at))] as const;
  });
}

/** Recorte que descobre a peça da esquerda até a fração `progress` (0 a 1) da própria largura. */
export function useRevealClip(progress: MotionValue<number>) {
  return useTransform(progress, (value) => `inset(-8px ${(1 - Math.min(1, Math.max(0, value))) * 100}% -8px 0)`);
}

/** O ponto em que a linha está no índice fracionário `at`: o último ponto inteiro e a cabeça interpolada. */
export function indexAt(points: readonly Point[], at: number) {
  const last = points.length - 1;
  const clamped = Math.min(last, Math.max(0, at));
  const whole = Math.floor(clamped);
  const [x0, y0] = points[whole] ?? [0, 0];
  const [x1, y1] = points[Math.min(whole + 1, last)] ?? [x0, y0];
  const part = clamped - whole;
  return { whole, head: [x0 + (x1 - x0) * part, y0 + (y1 - y0) * part] as const };
}

/** O valor de uma série no índice fracionário `at`, interpolado entre os vizinhos. */
export function valueAtIndex(values: readonly number[], at: number) {
  const points = values.map((value, index) => [index, value] as const);
  return indexAt(points, at).head[1];
}

/** Os pontos `[índice, valor]` da série até o índice fracionário `at`, com a ponta interpolada. */
export function pointsTo(values: readonly number[], at: number): Point[] {
  const end = Math.min(values.length - 1, Math.max(0, at));
  const points: Point[] = values.slice(0, Math.floor(end) + 1).map((value, index) => [index, value] as const);
  if (end > Math.floor(end)) points.push([end, valueAtIndex(values, end)]);
  return points;
}
