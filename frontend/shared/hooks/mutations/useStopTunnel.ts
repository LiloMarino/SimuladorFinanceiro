import { useMutation } from "@tanstack/react-query";
import { toast } from "sonner";
import { apiFetch } from "@/shared/lib/api/apiFetch";

export function useStopTunnel() {
  return useMutation({
    mutationFn: () => apiFetch("/api/tunnel/stop", { method: "POST" }),
    onError: (err) => toast.error(`Não foi possível desligar o link: ${err.message}`),
  });
}
