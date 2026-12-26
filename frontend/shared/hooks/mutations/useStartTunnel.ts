import { useMutation } from "@tanstack/react-query";
import { toast } from "sonner";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import type { TunnelStatus } from "@/types";

/** O andamento chega por tunnel_status_update, que o `useTunnelStatus` aplica no cache. */
export function useStartTunnel() {
  return useMutation({
    mutationFn: () => apiFetch<TunnelStatus>("/api/tunnel/start", { method: "POST" }),
    onError: (err) => toast.error(`Não foi possível gerar o link: ${err.message}`),
  });
}
