import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { eventAccountKey } from "@/shared/lib/active-account";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { OptionSeriesPage } from "@/types";
import { matchesPinnedStrike } from "../../lib/option-goals";

/**
 * A tabela de opções de uma ação para a conta que opera, com o preço combinado `strike`, que está na
 * tela. A leitura registra no servidor o pedido, e cada pregão e cada negócio o entregam pronto por
 * option_series:{ticker}. Enquanto o preço novo é lido, `isPlaceholderData` indica que a tabela na
 * tela ainda é a do anterior.
 */
export function useOptionSeries(ticker: string, strike: string | null) {
  const queryClient = useQueryClient();
  const { accountKey } = useActiveAccount();
  const queryKey = queryKeys.optionSeries(accountKey, ticker, strike);

  useRealtime(`option_series:${ticker}`, (event) => {
    if (eventAccountKey(event.account) !== accountKey || !matchesPinnedStrike(event.strike, strike)) return;
    void applyRealtime<OptionSeriesPage>(queryClient, queryKey, event.page);
  });

  return useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      apiFetch<OptionSeriesPage>(`/api/derivatives/options/${ticker}${strike === null ? "" : `?strike=${strike}`}`, {
        signal,
        activeAccount: true,
      }),
    staleTime: 0,
    // Só o pedido da tela recebe avisos: a tabela de um preço que saiu dela é lida de novo
    gcTime: 0,
    placeholderData: keepPreviousData,
  });
}
