import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import type { CompanyIssuancePreview } from "@/types";
import { companyKeys } from "../company-keys";

/** O que a emissão de `quotas` ações faz: o que entra e o controle do dono. */
export function useCompanyIssuancePreview(companyId: number, quotas: number) {
  const queryClient = useQueryClient();
  const queryKey = companyKeys.issuancePreview(companyId, quotas);

  useRealtime(
    `company_issuance_preview:${companyId}`,
    (event) => {
      if (event.quotas !== quotas) return;
      void applyRealtime<PreviewOutcome<CompanyIssuancePreview>>(queryClient, queryKey, outcomeOfPreviewEvent(event));
    },
    quotas > 0,
  );

  const { data, ...query } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<CompanyIssuancePreview>(`/api/companies/${companyId}/issuance/preview?quotas=${quotas}`, {
        signal,
      }),
    enabled: quotas > 0,
    placeholderData: keepPreviousData,
    staleTime: 0,
  });

  return { ...query, preview: data?.preview ?? undefined, refused: data?.refused ?? null };
}
