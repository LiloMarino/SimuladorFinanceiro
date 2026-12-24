import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { StateCompanyDetail } from "@/types";

/**
 * A estatal por trás de uma ação: origem, valor justo, dividendos, política e quem tem as ações.
 * Vem nula quando a ação não é estatal ou a partida não tem o Governo. A cada pregão o servidor
 * entrega a estatal por `state_company_update:{ticker}`; no fechamento do mês o aviso pede também
 * a releitura do resultado por ano e da história de preço.
 */
export function useStateCompanyDetail(ticker: string, { enabled = true }: { enabled?: boolean } = {}) {
  const queryClient = useQueryClient();
  const queryKey = queryKeys.stateCompanyDetail(ticker);

  useRealtime(
    `state_company_update:${ticker}`,
    ({ detail, reread_months }) => {
      void applyRealtime<StateCompanyDetail | null>(queryClient, queryKey, detail);
      if (reread_months) {
        void queryClient.invalidateQueries({ queryKey: queryKeys.stateCompanyYears(ticker) });
        void queryClient.invalidateQueries({ queryKey: queryKeys.stateCompanyHistory(ticker) });
      }
    },
    enabled,
  );

  return useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      apiFetch<StateCompanyDetail | null>(`/api/variable-income/${ticker}/state-company`, { signal }),
    enabled,
    staleTime: 0,
  });
}
