import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { eventAccountKey } from "@/shared/lib/active-account";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { FixedIncomeListing } from "@/types";

/**
 * A renda fixa da conta ativa numa lista só: o que está à venda e o que ela tem. O aviso
 * `fixed_income_list_update` traz a lista de cada conta que o jogador opera, e cada uma entra no
 * cache da própria conta.
 */
export function useFixedIncomeAssets() {
  const queryClient = useQueryClient();
  const { accountKey } = useActiveAccount();

  useRealtime("fixed_income_list_update", ({ offers, account }) => {
    void applyRealtime<FixedIncomeListing[]>(queryClient, queryKeys.fixedIncomeList(eventAccountKey(account)), offers);
  });

  return useQuery({
    queryKey: queryKeys.fixedIncomeList(accountKey),
    queryFn: ({ signal }) => apiFetch<FixedIncomeListing[]>("/api/fixed-income", { signal, activeAccount: true }),
    staleTime: 0,
  });
}
