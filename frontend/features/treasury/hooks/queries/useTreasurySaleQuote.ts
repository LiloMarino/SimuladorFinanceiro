import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { useSettledValue } from "@/shared/hooks/useSettledValue";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import { answersRequest } from "@/shared/lib/realtime/preview-request";
import type { TreasurySaleQuote } from "@/types";

/**
 * A venda de `gross` reais do título hoje, a mercado: IOF, IR, líquido e a comparação com esperar o
 * vencimento. `gross` nulo é vender tudo, pelo valor do dia; zero não pede cotação. `stale` diz que a
 * cotação na tela ainda é a de outro pedido.
 */
export function useTreasurySaleQuote(id: string, gross: string | null) {
  const debouncedGross = useSettledValue(gross, 300);
  const { accountKey } = useActiveAccount();
  const queryClient = useQueryClient();
  const queryKey = queryKeys.treasurySaleQuote(id, accountKey, debouncedGross);
  const enabled = debouncedGross === null || Number(debouncedGross) > 0;

  useRealtime(
    `treasury_sale_preview:${id}`,
    (event) => {
      if (!answersRequest(event, { account: accountKey, amount: debouncedGross })) return;
      const outcome = outcomeOfPreviewEvent(event);
      void applyRealtime<PreviewOutcome<TreasurySaleQuote>>(queryClient, queryKey, outcome);
    },
    enabled,
  );

  const { data, ...query } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<TreasurySaleQuote>(
        `/api/treasury/${id}/quote${debouncedGross === null ? "" : `?gross=${encodeURIComponent(debouncedGross)}`}`,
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
    stale: query.isPlaceholderData || debouncedGross !== gross,
  };
}
