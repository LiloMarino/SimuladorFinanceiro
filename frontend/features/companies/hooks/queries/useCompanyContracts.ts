import { useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { CompanyContracts } from "@/types";
import { companyKeys } from "../company-keys";

/** Os contratos de fornecimento da empresa; a cada proposta, resposta ou entrega o servidor entrega a lista nova. */
export function useCompanyContracts(companyId: number, { enabled = true }: { enabled?: boolean } = {}) {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: companyKeys.contracts(companyId),
    queryFn: ({ signal }) => apiFetch<CompanyContracts>(`/api/companies/${companyId}/contracts`, { signal }),
    enabled,
    staleTime: 0,
  });

  useRealtime(`company_contracts_update:${companyId}`, (contracts) => {
    void applyRealtime<CompanyContracts>(queryClient, companyKeys.contracts(companyId), contracts);
  });

  return query;
}
