import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { CompanyDebentureRequest, CompanyDebt } from "@/types";
import { companyKeys } from "../company-keys";

/** Emite debêntures: o dinheiro entra no caixa à medida que os compradores levam os títulos. */
export function useIssueCompanyDebentures(companyId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: CompanyDebentureRequest) =>
      apiFetch<CompanyDebt>(`/api/companies/${companyId}/debentures`, { method: "POST", body: request }),
    onSettled: () =>
      Promise.all([
        queryClient.invalidateQueries({ queryKey: companyKeys.debts(companyId) }),
        queryClient.invalidateQueries({ queryKey: companyKeys.panel(companyId) }),
      ]),
    onError: (err) => toastApiError(err),
  });
}
