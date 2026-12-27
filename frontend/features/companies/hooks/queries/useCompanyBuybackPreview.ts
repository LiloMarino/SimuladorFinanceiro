import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { fetchPreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import type { CompanyBuybackPreview } from "@/types";
import { companyKeys } from "../company-keys";

/** O que recomprar `quantity` ações a até `maxPrice` (decimal em string) faz: o custo e o que a empresa pode gastar. */
export function useCompanyBuybackPreview(companyId: number, quantity: number, maxPrice: string) {
  const { data, ...query } = useQuery({
    queryKey: companyKeys.buybackPreview(companyId, quantity, maxPrice),
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<CompanyBuybackPreview>(
        `/api/companies/${companyId}/buyback/preview?quantity=${quantity}&max_price=${maxPrice}`,
        { signal },
      ),
    enabled: quantity > 0 && Number(maxPrice) > 0,
    placeholderData: keepPreviousData,
    staleTime: 0,
  });

  return { ...query, preview: data?.preview ?? undefined, refused: data?.refused ?? null };
}
