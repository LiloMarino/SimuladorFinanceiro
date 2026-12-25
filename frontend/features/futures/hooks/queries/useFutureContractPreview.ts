import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { eventAccountKey } from "@/shared/lib/active-account";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { FutureContractOrderRequest, FutureContractPreview } from "@/types";

/**
 * O que a ordem de contrato futuro faz com o caixa, a garantia e a posição. O servidor guarda o
 * último pedido e entrega a prévia nova por future_contract_preview:{contract}. Enquanto a ordem nova
 * é conferida, `isPlaceholderData` indica que a prévia na tela ainda é a da anterior.
 */
export function useFutureContractPreview(order: FutureContractOrderRequest) {
  const queryClient = useQueryClient();
  const { accountKey } = useActiveAccount();
  const queryKey = queryKeys.futureContractPreview(accountKey, order);

  useRealtime(`future_contract_preview:${order.contract}`, ({ preview, account }) => {
    const previewed = preview.order;
    if (
      eventAccountKey(account) !== accountKey ||
      previewed.expiry !== order.expiry ||
      previewed.action !== order.action ||
      Number(previewed.quantity) !== Number(order.quantity)
    ) {
      return;
    }
    void applyRealtime<FutureContractPreview>(queryClient, queryKey, preview);
  });

  return useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      apiFetch<FutureContractPreview>("/api/derivatives/futures/preview", {
        method: "POST",
        body: order,
        signal,
        activeAccount: true,
      }),
    staleTime: 0,
    placeholderData: keepPreviousData,
  });
}
