import { useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { TunnelStatus } from "@/types";

/** Os convites da sala: o endereço na rede local e o estado do link pela internet. */
export function useTunnelStatus() {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: queryKeys.tunnelStatus(),
    queryFn: ({ signal }) => apiFetch<TunnelStatus>("/api/tunnel/status", { signal }),
    // O link muda sem o quadro na tela: cada abertura lê o estado de novo
    staleTime: 0,
  });

  useRealtime("tunnel_status_update", (status) => {
    void applyRealtime<TunnelStatus>(queryClient, queryKeys.tunnelStatus(), status);
  });

  return query;
}
