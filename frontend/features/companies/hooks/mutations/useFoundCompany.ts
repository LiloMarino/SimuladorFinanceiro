import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { CompanyFoundRequest, CompanyPanel } from "@/types";
import { companyKeys } from "../company-keys";

/** Funda a empresa com o capital que sai da carteira pessoal; devolve o painel da empresa nova. */
export function useFoundCompany() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: CompanyFoundRequest) =>
      apiFetch<CompanyPanel>("/api/companies", { method: "POST", body: request }),
    // A sala é relida antes de abrir o painel: ele só abre para a empresa que a lista dá como sua
    onSuccess: async (panel) => {
      queryClient.setQueryData(companyKeys.panel(panel.company_id), panel);
      await queryClient.invalidateQueries({ queryKey: companyKeys.room() });
    },
    onSettled: () => void queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() }),
    onError: (err) => toastApiError(err),
  });
}
