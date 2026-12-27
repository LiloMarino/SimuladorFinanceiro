import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { bankKeys } from "@/shared/hooks/bank-keys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { BankCaptureRequest, BankCreditRequest, BankLendingRequest, BankPanel, BankPayoutRequest } from "@/types";

type PlanRequests = {
  capture: BankCaptureRequest;
  credit: BankCreditRequest;
  lending: BankLendingRequest;
  payout: BankPayoutRequest;
};

/** Grava uma das alavancas do dono; o servidor devolve o painel com o plano novo. */
export function useChangeBankPlan<Lever extends keyof PlanRequests>(bankId: number, lever: Lever) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: PlanRequests[Lever]) =>
      apiFetch<BankPanel>(`/api/banks/${bankId}/${lever}`, { method: "PUT", body: request }),
    onSuccess: (panel) => queryClient.setQueryData(bankKeys.panel(bankId), panel),
    onError: (err) => toastApiError(err),
  });
}
