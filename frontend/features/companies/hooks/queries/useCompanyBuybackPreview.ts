import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import type { CompanyBuybackPreview } from "@/types";
import { companyKeys } from "../company-keys";

/** O que recomprar `quantity` ações a até `maxPrice` (decimal em string) faz: o custo e o que a empresa pode gastar. */
export function useCompanyBuybackPreview(companyId: number, quantity: number, maxPrice: string) {
  const queryClient = useQueryClient();
  const queryKey = companyKeys.buybackPreview(companyId, quantity, maxPrice);
  const active = quantity > 0 && Number(maxPrice) > 0;

  useRealtime(
    `company_buyback_preview:${companyId}`,
    (event) => {
      if (event.quantity !== quantity || Number(event.max_price) !== Number(maxPrice)) return;
      void applyRealtime<PreviewOutcome<CompanyBuybackPreview>>(queryClient, queryKey, outcomeOfPreviewEvent(event));
    },
    active,
  );

  const { data, ...query } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<CompanyBuybackPreview>(
        `/api/companies/${companyId}/buyback/preview?quantity=${quantity}&max_price=${maxPrice}`,
        { signal },
      ),
    enabled: active,
    placeholderData: keepPreviousData,
    staleTime: 0,
  });

  return { ...query, preview: data?.preview ?? undefined, refused: data?.refused ?? null };
}
