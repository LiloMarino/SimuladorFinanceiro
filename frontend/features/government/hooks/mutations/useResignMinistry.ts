import { useMutation } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { toastApiError } from "@/shared/notifications/toast-api-error";

/** O ministro entrega o cargo: a pasta volta ao presidente e o partido segue na base. */
export function useResignMinistry() {
  return useMutation({
    mutationFn: () => apiFetch("/api/government/deals/resign", { method: "POST" }),
    onError: (err) => toastApiError(err),
  });
}
