import { useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtimeDelta } from "@/shared/lib/realtime/apply-realtime";
import type { News } from "@/types";

/**
 * As manchetes da partida que citam o ativo, da mais antiga para a mais nova. A manchete nova
 * chega pelo aviso do Jornal e entra no fim da lista quando cita o ativo.
 */
export function useAssetNews(ticker: string | undefined) {
  const queryClient = useQueryClient();

  useRealtime(
    "news_published",
    (news) => {
      if (!ticker || !news.tickers.includes(ticker)) return;
      void applyRealtimeDelta<News[]>(queryClient, queryKeys.assetNews(ticker), (items) =>
        items.some((item) => item.id === news.id) ? items : [...items, news],
      );
    },
    !!ticker,
  );

  return useQuery({
    queryKey: queryKeys.assetNews(ticker ?? ""),
    queryFn: ({ signal }) => apiFetch<News[]>(`/api/variable-income/${ticker}/news`, { signal }),
    enabled: !!ticker,
  });
}
