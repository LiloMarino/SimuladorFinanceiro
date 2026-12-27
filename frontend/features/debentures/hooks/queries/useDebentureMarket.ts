import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { eventAccountKey } from "@/shared/lib/active-account";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { DebentureMarket } from "@/types";

/**
 * As debêntures à venda, a carteira e os créditos de calote da conta ativa. O aviso
 * `debentures_update` traz o mercado de cada conta que o jogador opera, e cada um entra no cache
 * da própria conta.
 */
export function useDebentureMarket({ enabled = true }: { enabled?: boolean } = {}) {
  const queryClient = useQueryClient();
  const { accountKey } = useActiveAccount();

  useRealtime(
    "debentures_update",
    ({ market, account }) => {
      void applyRealtime<DebentureMarket>(queryClient, queryKeys.debentureMarket(eventAccountKey(account)), market);
    },
    enabled,
  );

  return useQuery({
    queryKey: queryKeys.debentureMarket(accountKey),
    queryFn: ({ signal }) => apiFetch<DebentureMarket>("/api/debentures", { signal, activeAccount: true }),
    staleTime: 0,
    enabled,
  });
}
