import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { useSettledValue } from "@/shared/hooks/useSettledValue";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import { answersRequest } from "@/shared/lib/realtime/preview-request";
import type { DebentureSalePreview } from "@/types";

/**
 * O que vender `amount` reais faz hoje: a curva, o preço do dia, o imposto e o que entra no caixa.
 * `amount` nulo é vender tudo, pelo valor do dia; zero não pede prévia. `stale` diz que a prévia na
 * tela ainda é a de outro pedido.
 */
export function useDebentureSalePreview(id: string, amount: string | null) {
  const debouncedAmount = useSettledValue(amount, 300);
  const { accountKey } = useActiveAccount();
  const queryClient = useQueryClient();
  const queryKey = queryKeys.debentureSalePreview(id, accountKey, debouncedAmount);
  const enabled = debouncedAmount === null || Number(debouncedAmount) > 0;

  useRealtime(
    `debenture_sale_preview:${id}`,
    (event) => {
      if (!answersRequest(event, { account: accountKey, amount: debouncedAmount })) return;
      const outcome = outcomeOfPreviewEvent(event);
      void applyRealtime<PreviewOutcome<DebentureSalePreview>>(queryClient, queryKey, outcome);
    },
    enabled,
  );

  const { data, ...query } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<DebentureSalePreview>(
        `/api/debentures/${id}/sale-preview${debouncedAmount === null ? "" : `?amount=${encodeURIComponent(debouncedAmount)}`}`,
        { signal, activeAccount: true },
      ),
    enabled,
    placeholderData: keepPreviousData,
    staleTime: 0,
  });

  return {
    ...query,
    preview: data?.preview ?? undefined,
    refused: data?.refused ?? null,
    stale: query.isPlaceholderData || debouncedAmount !== amount,
  };
}
