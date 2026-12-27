import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { CompanyPanel } from "@/types";
import { companyKeys } from "../company-keys";

/** Abre uma fábrica com o caixa da empresa; o servidor devolve o painel com ela. */
export function useOpenCompanyFactory(companyId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: () => apiFetch<CompanyPanel>(`/api/companies/${companyId}/factories`, { method: "POST" }),
    onSuccess: (panel) => queryClient.setQueryData(companyKeys.panel(companyId), panel),
    onError: (err) => toastApiError(err),
  });
}

/** Fecha uma fábrica: metade do valor contábil volta ao caixa, e a rescisão sai dele. */
export function useCloseCompanyFactory(companyId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (factoryId: number) =>
      apiFetch<CompanyPanel>(`/api/companies/${companyId}/factories/${factoryId}`, { method: "DELETE" }),
    onSuccess: (panel) => queryClient.setQueryData(companyKeys.panel(companyId), panel),
    onError: (err) => toastApiError(err),
  });
}
