import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { useSettledValue } from "@/shared/hooks/useSettledValue";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import { answersRequest } from "@/shared/lib/realtime/preview-request";
import type { FixedIncomeRedemptionQuote } from "@/types";

/**
 * Cotação do resgate (bruto, IOF, IR e líquido) para o valor que o jogador quer receber no caixa;
 * `amount` nulo é tudo o que dá para receber hoje. `stale` diz que a cotação na tela ainda é a de
 * outro pedido.
 */
export function useFixedIncomeRedemption(id: string, amount: string | null, enabled: boolean) {
  const debouncedAmount = useSettledValue(amount, 300);
  const { accountKey } = useActiveAccount();
  const queryClient = useQueryClient();
  const queryKey = queryKeys.fixedIncomeRedemption(id, accountKey, debouncedAmount);
  // A posição pede o resgate de tudo ao lado da boleta, que pede o valor digitado: cada um tem o seu pedido
  const subject = debouncedAmount === null ? `${id}/all` : id;

  useRealtime(
    `redemption_quote_preview:${subject}`,
    (event) => {
      if (!answersRequest(event, { account: accountKey, amount: debouncedAmount })) return;
      const outcome = outcomeOfPreviewEvent(event);
      void applyRealtime<PreviewOutcome<FixedIncomeRedemptionQuote>>(queryClient, queryKey, outcome);
    },
    enabled,
  );

  const { data, ...query } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<FixedIncomeRedemptionQuote>(
        `/api/fixed-income/${id}/redemption${debouncedAmount === null ? "" : `?amount=${encodeURIComponent(debouncedAmount)}`}`,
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
