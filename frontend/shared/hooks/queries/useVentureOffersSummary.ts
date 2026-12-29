import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { VentureOffersSummary } from "@/types";

/** O número de Ofertas públicas no menu: as vendas abertas com o que comprar e as preferências que o jogador ainda pode usar. */
export function useVentureOffersSummary({ enabled = true }: { enabled?: boolean } = {}) {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: queryKeys.ventureOffersSummary(),
    queryFn: ({ signal }) => apiFetch<VentureOffersSummary>("/api/ventures/offers/summary", { signal }),
    staleTime: 0,
    enabled,
  });

  useRealtime(
    "venture_offers_summary_update",
    (summary) => {
      void applyRealtime<VentureOffersSummary>(queryClient, queryKeys.ventureOffersSummary(), summary);
    },
    enabled,
  );

  return query;
}
