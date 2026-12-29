import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { CompanyContributionRequest, CompanyContributionResponse } from "@/types";
import { companyKeys } from "../company-keys";

/** Leva dinheiro da carteira pessoal para o caixa da empresa, em troca de ações. */
export function useContributeToCompany(companyId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: CompanyContributionRequest) =>
      apiFetch<CompanyContributionResponse>(`/api/companies/${companyId}/contributions`, {
        method: "POST",
        body: request,
      }),
    onSettled: () =>
      void Promise.all([
        queryClient.invalidateQueries({ queryKey: companyKeys.panel(companyId) }),
        queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.variableIncome() }),
      ]),
    onError: (err) => toastApiError(err),
  });
}
