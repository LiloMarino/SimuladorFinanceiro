const INNER = 44;
const OUTER = 100;
const ROWS = 6;

/** As cadeiras de um plenário em meia-lua de raio 100, ordenadas da esquerda para a direita. */
export function seatPositions(count: number) {
  const radii = Array.from({ length: ROWS }, (_, row) => INNER + ((OUTER - INNER) * row) / (ROWS - 1));
  const sum = radii.reduce((total, radius) => total + radius, 0);
  // Cada fileira leva cadeiras na proporção do raio, e a sobra do arredondamento vai para a de fora
  const perRow = radii.map((radius) => Math.floor((count * radius) / sum));
  const placed = perRow.reduce((total, seats) => total + seats, 0);
  for (let extra = 0; extra < count - placed; extra += 1) {
    const row = ROWS - 1 - (extra % ROWS);
    perRow[row] = (perRow[row] ?? 0) + 1;
  }
  const points = radii
    .flatMap((radius, row) => {
      const seats = perRow[row] ?? 0;
      return Array.from({ length: seats }, (_, index) => {
        const angle = Math.PI * (1 - (index + 0.5) / seats);
        return { angle, x: radius * Math.cos(angle), y: -radius * Math.sin(angle) };
      });
    })
    .sort((a, b) => b.angle - a.angle);
  return { points, radius: (OUTER - INNER) / (ROWS - 1) / 2 - 1 };
}
