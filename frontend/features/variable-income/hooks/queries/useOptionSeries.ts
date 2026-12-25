import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { eventAccountKey } from "@/shared/lib/active-account";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { OptionSeriesPage } from "@/types";

/**
 * A tabela de opções de uma ação para a conta que opera. A leitura registra no servidor o interesse
 * na tabela, e cada pregão e cada negócio a entregam pronta por option_series:{ticker}.
 */
export function useOptionSeries(ticker: string) {
  const queryClient = useQueryClient();
  const { accountKey } = useActiveAccount();

  useRealtime(`option_series:${ticker}`, ({ page, account }) => {
    void applyRealtime<OptionSeriesPage>(queryClient, queryKeys.optionSeries(eventAccountKey(account), ticker), page);
  });

  return useQuery({
    queryKey: queryKeys.optionSeries(accountKey, ticker),
    queryFn: ({ signal }) =>
      apiFetch<OptionSeriesPage>(`/api/derivatives/options/${ticker}`, { signal, activeAccount: true }),
    staleTime: 0,
  });
}
