import { useMutation, useQueryClient } from "@tanstack/react-query";
import { fundKeys } from "@/shared/hooks/fund-keys";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { FundRiskTypeRequest, FundSummary } from "@/types";

/** Muda o tipo de risco antes da listagem; vale na hora. */
export function useSetFundRiskType(fundId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: FundRiskTypeRequest) =>
      apiFetch<FundSummary>(`/api/funds/${fundId}/risk-type`, { method: "PUT", body: request }),
    onSettled: () => void queryClient.invalidateQueries({ queryKey: fundKeys.all() }),
    onError: (err) => toastApiError(err),
  });
}
