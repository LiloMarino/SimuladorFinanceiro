import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { CompanyShares } from "@/types";
import { companyKeys } from "../company-keys";

/** As ações de uma empresa como quem consulta as vê; a cada mudança o servidor entrega o painel novo. */
export function useCompanyShares(companyId: number) {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: companyKeys.shares(companyId),
    queryFn: ({ signal }) => apiFetch<CompanyShares>(`/api/companies/${companyId}/shares`, { signal }),
    staleTime: 0,
  });

  useRealtime(`company_shares_update:${companyId}`, (shares) => {
    void applyRealtime<CompanyShares>(queryClient, companyKeys.shares(companyId), shares);
  });

  return query;
}
