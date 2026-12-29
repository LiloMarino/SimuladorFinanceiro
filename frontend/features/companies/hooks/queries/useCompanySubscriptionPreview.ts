import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import type { FundIssuanceSubscriptionPreview } from "@/types";
import { companyKeys } from "../company-keys";

/** O custo e o teto da compra de `quotas` ações na preferência da emissão. */
export function useCompanySubscriptionPreview(companyId: number, quotas: number) {
  const queryClient = useQueryClient();
  const queryKey = companyKeys.subscriptionPreview(companyId, quotas);

  useRealtime(
    `company_subscription_preview:${companyId}`,
    (event) => {
      if (event.quotas !== quotas) return;
      void applyRealtime<PreviewOutcome<FundIssuanceSubscriptionPreview>>(
        queryClient,
        queryKey,
        outcomeOfPreviewEvent(event),
      );
    },
    quotas > 0,
  );

  const { data, ...query } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<FundIssuanceSubscriptionPreview>(
        `/api/companies/${companyId}/issuance/subscription-preview?quotas=${quotas}`,
        { signal },
      ),
    enabled: quotas > 0,
    placeholderData: keepPreviousData,
    staleTime: 0,
  });

  return { ...query, preview: data?.preview ?? undefined, refused: data?.refused ?? null };
}
