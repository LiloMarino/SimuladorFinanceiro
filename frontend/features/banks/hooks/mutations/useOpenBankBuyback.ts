import { useMutation, useQueryClient } from "@tanstack/react-query";
import { bankKeys } from "@/shared/hooks/bank-keys";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { FundBuybackRequest } from "@/types";

/** Abre a recompra: uma ordem de compra do banco, paga com o caixa dele, que queima as ações compradas. */
export function useOpenBankBuyback(bankId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: FundBuybackRequest) =>
      apiFetch<void>(`/api/banks/${bankId}/buyback`, { method: "POST", body: request }),
    onSettled: () =>
      void Promise.all([
        queryClient.invalidateQueries({ queryKey: bankKeys.all() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() }),
      ]),
    onError: (err) => toastApiError(err),
  });
}
