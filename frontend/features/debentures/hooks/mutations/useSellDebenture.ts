import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { DebentureAmountRequest } from "@/types";

export function useSellDebenture(assetId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (body: DebentureAmountRequest) =>
      apiFetch(`/api/debentures/${assetId}/sell`, { method: "POST", body, activeAccount: true }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.debentures() });
      void queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() });
      void queryClient.invalidateQueries({ queryKey: queryKeys.simulationState() });
    },
    onError: (err) => toastApiError(err),
  });
}
