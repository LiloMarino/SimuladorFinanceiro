import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { FundIssuanceSubscriptionRequest } from "@/types";
import { companyKeys } from "../company-keys";

/** Compra ações novas na preferência da emissão, ao preço fixo do anúncio. */
export function useSubscribeCompanyIssuance(companyId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: FundIssuanceSubscriptionRequest) =>
      apiFetch<void>(`/api/companies/${companyId}/issuance/subscriptions`, { method: "POST", body: request }),
    onSettled: () =>
      void Promise.all([
        queryClient.invalidateQueries({ queryKey: companyKeys.all() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.ventureOffers() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() }),
      ]),
    onError: (err) => toastApiError(err),
  });
}
