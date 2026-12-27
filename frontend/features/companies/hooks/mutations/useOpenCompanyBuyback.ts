import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { FundBuybackRequest } from "@/types";
import { companyKeys } from "../company-keys";

/** Abre a recompra: uma ordem de compra da empresa, paga com o caixa dela, que queima as ações compradas. */
export function useOpenCompanyBuyback(companyId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: FundBuybackRequest) =>
      apiFetch<void>(`/api/companies/${companyId}/buyback`, { method: "POST", body: request }),
    onSettled: () =>
      void Promise.all([
        queryClient.invalidateQueries({ queryKey: companyKeys.all() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() }),
      ]),
    onError: (err) => toastApiError(err),
  });
}
