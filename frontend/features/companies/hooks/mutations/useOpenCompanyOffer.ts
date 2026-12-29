import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { FundOfferRequest } from "@/types";
import { companyKeys } from "../company-keys";

/** Abre o capital: a oferta pública de ações novas da empresa. */
export function useOpenCompanyOffer(companyId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: FundOfferRequest) =>
      apiFetch<void>(`/api/companies/${companyId}/offer`, { method: "POST", body: request }),
    onSettled: () =>
      void Promise.all([
        queryClient.invalidateQueries({ queryKey: companyKeys.all() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.ventureOffers() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() }),
      ]),
    onError: (err) => toastApiError(err),
  });
}
