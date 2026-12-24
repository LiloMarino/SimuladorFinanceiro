import { useMutation, useQueryClient } from "@tanstack/react-query";
import { fundKeys } from "@/shared/hooks/fund-keys";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { FundRiskTypeRequest } from "@/types";

/** O gestor leva à votação dos cotistas a troca do tipo de risco. */
export function useProposeFundRiskType(fundId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: FundRiskTypeRequest) =>
      apiFetch<void>(`/api/funds/${fundId}/assembly/risk-type`, { method: "POST", body: request }),
    onSettled: () => void queryClient.invalidateQueries({ queryKey: fundKeys.all() }),
    onError: (err) => toastApiError(err),
  });
}
