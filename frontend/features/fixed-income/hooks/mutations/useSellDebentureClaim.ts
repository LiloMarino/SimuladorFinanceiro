import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";

/** Vende o crédito de um calote pela oferta à vista: o dinheiro entra hoje e o acordo deixa de ser seu. */
export function useSellDebentureClaim(claimId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: () => apiFetch(`/api/debentures/claims/${claimId}/sell`, { method: "POST", activeAccount: true }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.debentures() });
      void queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() });
      void queryClient.invalidateQueries({ queryKey: queryKeys.simulationState() });
    },
    onError: (err) => toastApiError(err),
  });
}
