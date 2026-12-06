export type CloseChange = {
  /** Variação do fechamento contra o do pregão anterior, em fração (0,0141 = 1,41%) */
  share: number;
  tone: "up" | "down" | "flat";
};

/** A variação do fechamento contra o fechamento anterior; o primeiro pregão do histórico não tem contra o que comparar. */
export function closeChange(close: number, previousClose: number | undefined): CloseChange | null {
  if (previousClose === undefined || previousClose === 0) return null;
  const share = close / previousClose - 1;
  return { share, tone: share > 0 ? "up" : share < 0 ? "down" : "flat" };
}
