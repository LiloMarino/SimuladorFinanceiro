import { useMutation } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { toastApiError } from "@/shared/notifications/toast-api-error";

/** O presidente demite o ministro: a pasta volta a ele e o partido segue na base. */
export function useDismissMinister() {
  return useMutation({
    mutationFn: (dealId: number) => apiFetch(`/api/government/deals/${dealId}/dismiss`, { method: "POST" }),
    onError: (err) => toastApiError(err),
  });
}
