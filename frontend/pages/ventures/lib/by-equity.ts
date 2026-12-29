/** O maior patrimônio primeiro; quem não tem patrimônio calculado fica no fim. */
export function byEquity<T>(items: T[], equity: (item: T) => number | null): T[] {
  const value = (item: T) => equity(item) ?? Number.NEGATIVE_INFINITY;
  return [...items].sort((a, b) => value(b) - value(a));
}
