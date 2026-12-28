import { useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { useRealtime } from "@/shared/hooks/useRealtime";
import type { CompanyRanking } from "@/types";
import { companyKeys } from "../company-keys";

/** O ranking de cada setor. Ele muda quando o mês fecha: a sala nova que chega por `companies_list_update` pede a releitura. */
export function useCompanyRanking() {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: companyKeys.ranking(),
    queryFn: ({ signal }) => apiFetch<CompanyRanking>("/api/companies/ranking", { signal }),
  });

  useRealtime("companies_list_update", () => {
    void queryClient.invalidateQueries({ queryKey: companyKeys.ranking(), exact: true });
  });

  return query;
}
