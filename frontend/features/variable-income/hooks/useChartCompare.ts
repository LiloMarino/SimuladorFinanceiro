import { useMemo, useState } from "react";
import { alignToDays, closesOf, IBOVESPA_TARGET, ibovespaOf, type ComparePoint } from "../lib/chart-compare";
import { useIbovespa } from "./queries/useIbovespa";
import { useVariableIncomeStock } from "./queries/useVariableIncomeStock";

/**
 * A comparação do gráfico: o que o jogador escolheu (outro ativo ou o Ibovespa) e a série dele nos pregões do
 * ativo principal. `series` é `null` sem comparação e vazia enquanto a escolhida carrega.
 */
export function useChartCompare(days: string[], enabled: boolean) {
  const [target, setTarget] = useState<string | null>(null);
  const isIbovespa = target === IBOVESPA_TARGET;
  const otherTicker = enabled && target !== null && !isIbovespa ? target : undefined;
  const other = useVariableIncomeStock(otherTicker);
  const ibovespa = useIbovespa(enabled && isIbovespa);

  const otherHistory = other.data?.history;
  const ibovespaPoints = ibovespa.data;
  const series = useMemo<ComparePoint[] | null>(() => {
    if (!enabled || target === null) return null;
    const points = isIbovespa ? ibovespaOf(ibovespaPoints ?? []) : closesOf(otherHistory ?? []);
    return alignToDays(points, days);
  }, [enabled, target, isIbovespa, ibovespaPoints, otherHistory, days]);

  return { target, setTarget, series, failed: isIbovespa ? ibovespa.isError : other.isError };
}
