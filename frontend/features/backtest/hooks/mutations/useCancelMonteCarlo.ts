import { useMutation } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { toastApiError } from "@/shared/notifications/toast-api-error";

/** Cancela a rodada: nada é salvo e a partida em curso some. */
export function useCancelMonteCarlo() {
  return useMutation({
    mutationFn: () => apiFetch<void>("/api/monte-carlo/cancel", { method: "POST" }),
    onError: (err) => toastApiError(err),
  });
}
