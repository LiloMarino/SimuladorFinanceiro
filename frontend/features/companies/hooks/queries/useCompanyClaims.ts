import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import type { DebentureClaim, DebentureMarket } from "@/types";
import { companyKeys } from "../company-keys";

/** O que quem consulta tem a receber da empresa que deu calote, lido do mercado de debêntures. */
export function useCompanyClaims(companyId: number, { enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: companyKeys.claims(),
    queryFn: ({ signal }) => apiFetch<DebentureMarket>("/api/debentures", { signal }),
    select: (market): DebentureClaim[] => market.claims.filter((claim) => claim.issuer.company_id === companyId),
    enabled,
  });
}
