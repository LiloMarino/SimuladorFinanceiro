import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { DebentureMarket } from "@/types";

/**
 * As debêntures à venda, a carteira e os créditos de calote da conta ativa. O aviso
 * `debentures_update` traz o mercado inteiro de quem assina; ele não diz a conta, então vale para
 * a conta pessoal, e com uma gestora ativa a tela fica com a leitura HTTP dela.
 */
export function useDebentureMarket({ enabled = true }: { enabled?: boolean } = {}) {
  const queryClient = useQueryClient();
  const { accountKey } = useActiveAccount();

  useRealtime(
    "debentures_update",
    (market) => {
      if (accountKey !== "personal") return;
      void applyRealtime<DebentureMarket>(queryClient, queryKeys.debentures(), market);
    },
    enabled,
  );

  return useQuery({
    queryKey: queryKeys.debentures(),
    queryFn: ({ signal }) => apiFetch<DebentureMarket>("/api/debentures", { signal, activeAccount: true }),
    staleTime: 0,
    enabled,
  });
}
