import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { VentureOffers } from "@/types";

/** As ofertas públicas: a preferência de quem consulta, as abertas a todos e as encerradas. Quando algo muda, o servidor entrega as ofertas novas por `venture_offers_update`. */
export function useVentureOffers() {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: queryKeys.ventureOffersPage(),
    queryFn: ({ signal }) => apiFetch<VentureOffers>("/api/ventures/offers", { signal }),
    staleTime: 0,
  });

  useRealtime("venture_offers_update", (offers) => {
    void applyRealtime<VentureOffers>(queryClient, queryKeys.ventureOffersPage(), offers);
  });

  return query;
}
