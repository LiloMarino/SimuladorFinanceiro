import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { bankKeys } from "@/shared/hooks/bank-keys";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { BankContributionRequest, BankContributionResponse } from "@/types";

/** Leva dinheiro da carteira pessoal para o banco, em troca de ações. */
export function useContributeToBank(bankId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: BankContributionRequest) =>
      apiFetch<BankContributionResponse>(`/api/banks/${bankId}/contributions`, { method: "POST", body: request }),
    onSettled: () =>
      void Promise.all([
        queryClient.invalidateQueries({ queryKey: bankKeys.panel(bankId) }),
        queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.variableIncome() }),
      ]),
    onError: (err) => toastApiError(err),
  });
}
