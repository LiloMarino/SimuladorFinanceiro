import { useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { CompanyPanel } from "@/types";
import { companyKeys } from "../company-keys";

/** O painel da empresa, só do dono; a cada mudança o servidor entrega o painel novo. */
export function useCompany(companyId: number) {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: companyKeys.panel(companyId),
    queryFn: ({ signal }) => apiFetch<CompanyPanel>(`/api/companies/${companyId}`, { signal }),
    staleTime: 0,
  });

  useRealtime(`company_update:${companyId}`, (panel) => {
    void applyRealtime<CompanyPanel>(queryClient, companyKeys.panel(companyId), panel);
  });

  return query;
}
