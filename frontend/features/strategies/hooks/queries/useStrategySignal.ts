import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { useSettledValue } from "@/shared/hooks/useSettledValue";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import { sameContent } from "@/shared/lib/utils/same-content";
import type { ParamValues } from "@/shared/lib/strategy-params";
import type { StrategySignal } from "@/types";
import { signalSubject } from "../../lib/strategy-preview";

/**
 * O que a estratégia olha numa ação, com os parâmetros em rascunho ou, com `saved`, com os da
 * configuração salva: o servidor valida campo a campo e devolve as linhas até o dia da partida.
 * O gráfico anterior fica na tela enquanto o novo chega; `stale` diz que ele ainda é o de outro
 * pedido.
 */
export function useStrategySignal(key: string, ticker: string | null, params: ParamValues | null, saved = false) {
  const settled = useSettledValue(params, 300);
  const queryClient = useQueryClient();
  const queryKey = queryKeys.strategySignal(key, ticker ?? "", settled ?? {}, saved);
  const enabled = ticker !== null && settled !== null;

  useRealtime(
    `strategy_signal_preview:${signalSubject(key, ticker ?? "", saved)}`,
    (event) => {
      if (!sameContent(event.params, settled)) return;
      void applyRealtime<PreviewOutcome<StrategySignal>>(queryClient, queryKey, outcomeOfPreviewEvent(event));
    },
    enabled,
  );

  const { data, ...query } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<StrategySignal>(`/api/strategies/${key}/signal`, {
        method: "POST",
        body: { params: settled, ticker, saved },
        signal,
      }),
    enabled,
    placeholderData: keepPreviousData,
    staleTime: 0,
  });

  return {
    ...query,
    preview: data?.preview ?? undefined,
    refused: data?.refused ?? null,
    stale: query.isPlaceholderData || !sameContent(settled, params),
  };
}
