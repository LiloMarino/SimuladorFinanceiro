import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { fetchPreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import type { FundIssuanceSubscriptionPreview } from "@/types";
import { companyKeys } from "../company-keys";

/** O custo e o teto da compra de `quotas` ações na preferência da emissão. */
export function useCompanySubscriptionPreview(companyId: number, quotas: number) {
  const { data, ...query } = useQuery({
    queryKey: companyKeys.subscriptionPreview(companyId, quotas),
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
