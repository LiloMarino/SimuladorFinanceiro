import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { eventAccountKey } from "@/shared/lib/active-account";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { OptionOrderRequest, OptionPreview } from "@/types";
import { matchesOptionOrder } from "../../lib/option-goals";

/**
 * O que a ordem de opção faz com o caixa, a garantia e o resultado no vencimento. O servidor guarda o
 * último pedido e entrega a prévia nova por option_preview:{ticker}. Enquanto a ordem nova é
 * conferida, `isPlaceholderData` indica que a prévia na tela ainda é a da anterior.
 */
export function useOptionPreview(ticker: string, order: OptionOrderRequest | null) {
  const queryClient = useQueryClient();
  const { accountKey } = useActiveAccount();
  const queryKey = queryKeys.optionPreview(accountKey, order ?? {});

  useRealtime(`option_preview:${ticker}`, ({ preview, account }) => {
    if (order === null || eventAccountKey(account) !== accountKey || !matchesOptionOrder(preview.order, order)) return;
    void applyRealtime<OptionPreview>(queryClient, queryKey, preview);
  });

  return useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      apiFetch<OptionPreview>("/api/derivatives/options/preview", {
        method: "POST",
        body: order,
        signal,
        activeAccount: true,
      }),
    enabled: order !== null,
    staleTime: 0,
    placeholderData: keepPreviousData,
  });
}
