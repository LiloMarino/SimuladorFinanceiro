import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { useSettledValue } from "@/shared/hooks/useSettledValue";
import { useStrategyRoute } from "@/shared/hooks/useStrategyRoute";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import { strategyFundId, strategyPaths } from "@/shared/lib/strategy-route";
import { sameContent } from "@/shared/lib/utils/same-content";
import type { ParamValues } from "@/shared/lib/strategy-params";
import type { StrategyViewData } from "@/types";
import { answersView } from "../../lib/strategy-preview";

/**
 * O ranking ou a alocação da estratégia sobre a carteira da conta do topo, com os parâmetros em
 * rascunho: o servidor valida campo a campo e calcula no dia da partida. O bloco anterior fica na
 * tela enquanto o novo chega; `stale` diz que ele ainda é o de outro pedido.
 */
export function useStrategyView(key: string, params: ParamValues | null) {
  const settled = useSettledValue(params, 300);
  const fundId = strategyFundId(useStrategyRoute());
  const account = fundId ?? "personal";
  const queryClient = useQueryClient();
  const queryKey = queryKeys.strategyView(account, key, settled ?? {});
  const enabled = settled !== null;

  useRealtime(
    `strategy_view_preview:${key}`,
    (event) => {
      if (!answersView(event, account, settled)) return;
      void applyRealtime<PreviewOutcome<StrategyViewData>>(queryClient, queryKey, outcomeOfPreviewEvent(event));
    },
    enabled,
  );

  const { data, ...query } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<StrategyViewData>(strategyPaths(fundId).view(key), {
        method: "POST",
        body: { params: settled },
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
