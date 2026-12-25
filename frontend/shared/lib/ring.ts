const point = (cx: number, cy: number, radius: number, angle: number) =>
  `${(cx + radius * Math.cos(angle)).toFixed(2)} ${(cy + radius * Math.sin(angle)).toFixed(2)}`;

/** Um setor do anel entre dois ângulos (radianos, a partir do topo, no sentido horário). */
export function ringArc(cx: number, cy: number, outer: number, inner: number, start: number, end: number) {
  const sweep = end - start;
  // Uma fatia que dá a volta inteira vira dois círculos concêntricos, preenchidos pela regra par-ímpar
  if (sweep >= 2 * Math.PI - 1e-6) {
    const circle = (r: number) =>
      `M${cx} ${cy - r} A${r} ${r} 0 1 1 ${cx} ${cy + r} A${r} ${r} 0 1 1 ${cx} ${cy - r} Z`;
    return `${circle(outer)} ${circle(inner)}`;
  }
  const large = sweep > Math.PI ? 1 : 0;
  return [
    `M${point(cx, cy, outer, start)}`,
    `A${outer} ${outer} 0 ${large} 1 ${point(cx, cy, outer, end)}`,
    `L${point(cx, cy, inner, end)}`,
    `A${inner} ${inner} 0 ${large} 0 ${point(cx, cy, inner, start)}`,
    "Z",
  ].join(" ");
}

/** Os ângulos de cada fatia, com uma folga entre vizinhas quando há mais de uma. */
export function sliceAngles(fractions: number[], gap = 0.03) {
  const total = fractions.reduce((sum, f) => sum + f, 0);
  const useGap = fractions.length > 1;
  let cursor = -Math.PI / 2;
  return fractions.map((fraction) => {
    const sweep = total > 0 ? (fraction / total) * 2 * Math.PI : 0;
    const start = cursor;
    cursor += sweep;
    const trim = useGap ? Math.min(gap / 2, sweep / 4) : 0;
    return { start: start + trim, end: cursor - trim };
  });
}
