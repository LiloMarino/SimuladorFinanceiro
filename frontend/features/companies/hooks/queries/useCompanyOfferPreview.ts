import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { fetchPreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import type { CompanyOfferPreview } from "@/types";
import { companyKeys } from "../company-keys";

/** O que abrir o capital com `quotas` ações faz: o que entra e o controle do dono. */
export function useCompanyOfferPreview(companyId: number, quotas: number) {
  const { data, ...query } = useQuery({
    queryKey: companyKeys.offerPreview(companyId, quotas),
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<CompanyOfferPreview>(`/api/companies/${companyId}/offer/preview?quotas=${quotas}`, {
        signal,
      }),
    enabled: quotas > 0,
    placeholderData: keepPreviousData,
    staleTime: 0,
  });

  return { ...query, preview: data?.preview ?? undefined, refused: data?.refused ?? null };
}
