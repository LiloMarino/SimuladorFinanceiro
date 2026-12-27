import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { CompanyPanel, CompanyPlanRequest } from "@/types";
import { companyKeys } from "../company-keys";

/** Grava o plano do mês seguinte; o servidor devolve o painel com ele em `next_plan`. */
export function useChangeCompanyPlan(companyId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: CompanyPlanRequest) =>
      apiFetch<CompanyPanel>(`/api/companies/${companyId}/plan`, { method: "PUT", body: request }),
    onSuccess: (panel) => queryClient.setQueryData(companyKeys.panel(companyId), panel),
    onError: (err) => toastApiError(err),
  });
}
