import { useMutation, useQueryClient } from "@tanstack/react-query";
import { bankKeys } from "@/shared/hooks/bank-keys";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { FundOfferRequest } from "@/types";

/** Abre o capital: a oferta pública de ações novas do banco. */
export function useOpenBankOffer(bankId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: FundOfferRequest) =>
      apiFetch<void>(`/api/banks/${bankId}/offer`, { method: "POST", body: request }),
    onSettled: () =>
      void Promise.all([
        queryClient.invalidateQueries({ queryKey: bankKeys.all() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.ventureOffers() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() }),
      ]),
    onError: (err) => toastApiError(err),
  });
}
