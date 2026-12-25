import { useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { eventAccountKey } from "@/shared/lib/active-account";
import type { DerivativePositions } from "@/types";

/**
 * As opções e os contratos futuros da conta: abertos, encerrados e chamadas de garantia. A pessoal é o
 * padrão; a ação e a página de futuros pedem `activeAccount`. Cada pregão e cada negócio trazem a conta
 * pronta por derivative_positions_update.
 */
export function useDerivativePositions({
  enabled = true,
  activeAccount = false,
}: { enabled?: boolean; activeAccount?: boolean } = {}) {
  const queryClient = useQueryClient();
  const { accountKey } = useActiveAccount();

  const query = useQuery({
    queryKey: queryKeys.derivativePositions(activeAccount ? accountKey : "personal"),
    queryFn: ({ signal }) => apiFetch<DerivativePositions>("/api/derivatives/positions", { signal, activeAccount }),
    enabled,
    refetchOnMount: "always",
  });

  useRealtime("derivative_positions_update", ({ positions, account }) => {
    void applyRealtime<DerivativePositions>(
      queryClient,
      queryKeys.derivativePositions(eventAccountKey(account)),
      positions,
    );
  });

  return query;
}
