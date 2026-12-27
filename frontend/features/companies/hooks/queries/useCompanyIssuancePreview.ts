import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { fetchPreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import type { CompanyIssuancePreview } from "@/types";
import { companyKeys } from "../company-keys";

/** O que a emissão de `quotas` ações faz: o que entra e o controle do dono. */
export function useCompanyIssuancePreview(companyId: number, quotas: number) {
  const { data, ...query } = useQuery({
    queryKey: companyKeys.issuancePreview(companyId, quotas),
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
