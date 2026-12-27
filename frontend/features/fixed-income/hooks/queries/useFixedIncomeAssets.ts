import { useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtimeDelta } from "@/shared/lib/realtime/apply-realtime";
import type { FixedIncomeOffer } from "@/types";
import { withBankOffers } from "../../lib/bank-offers";

/**
 * Títulos de renda fixa com a taxa do dia. O aviso com os títulos de banco, que chega a cada pregão,
 * entra direto na lista; sem eles o catálogo mudou, e a lista é lida de novo.
 */
export function useFixedIncomeAssets() {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: queryKeys.fixedIncomeList(),
    queryFn: ({ signal }) => apiFetch<FixedIncomeOffer[]>("/api/fixed-income", { signal }),
  });

  useRealtime("fixed_assets_update", ({ bank_offers: bankOffers }) => {
    if (bankOffers === null) {
      void queryClient.invalidateQueries({ queryKey: queryKeys.fixedIncomeList() });
      return;
    }
    void applyRealtimeDelta<FixedIncomeOffer[]>(queryClient, queryKeys.fixedIncomeList(), (current) =>
      withBankOffers(current, bankOffers),
    );
  });

  return query;
}
