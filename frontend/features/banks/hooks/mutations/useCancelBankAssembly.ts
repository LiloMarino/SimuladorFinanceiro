import { useMutation, useQueryClient } from "@tanstack/react-query";
import { bankKeys } from "@/shared/hooks/bank-keys";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";

/** Cancela o convite que o indicado ainda não respondeu. */
export function useCancelBankAssembly(bankId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: () => apiFetch<void>(`/api/banks/${bankId}/assembly`, { method: "DELETE" }),
    onSettled: () =>
      void Promise.all([
        queryClient.invalidateQueries({ queryKey: bankKeys.all() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() }),
      ]),
    onError: (err) => toastApiError(err),
  });
}
