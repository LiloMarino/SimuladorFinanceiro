import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import { companyKeys } from "../company-keys";

/** Cancela o resto da recompra; o que já foi comprado segue queimado. */
export function useCancelCompanyBuyback(companyId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: () => apiFetch<void>(`/api/companies/${companyId}/buyback`, { method: "DELETE" }),
    onSettled: () =>
      void Promise.all([
        queryClient.invalidateQueries({ queryKey: companyKeys.all() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() }),
      ]),
    onError: (err) => toastApiError(err),
  });
}
