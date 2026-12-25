import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { eventAccountKey } from "@/shared/lib/active-account";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { FutureContractsPage } from "@/types";

/**
 * Os contratos futuros à venda para a conta que opera. Cada pregão e cada negócio entregam a lista
 * pronta por future_contracts_update.
 */
export function useFutureContracts() {
  const queryClient = useQueryClient();
  const { accountKey } = useActiveAccount();

  useRealtime("future_contracts_update", ({ page, account }) => {
    void applyRealtime<FutureContractsPage>(queryClient, queryKeys.futureContracts(eventAccountKey(account)), page);
  });

  return useQuery({
    queryKey: queryKeys.futureContracts(accountKey),
    queryFn: ({ signal }) => apiFetch<FutureContractsPage>("/api/derivatives/futures", { signal, activeAccount: true }),
    staleTime: 0,
  });
}
