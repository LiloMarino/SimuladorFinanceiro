import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { useSimulationState } from "@/shared/hooks/queries/useSimulationState";
import type { CompanyHistory } from "@/types";
import { companyKeys } from "../company-keys";

/** Os meses fechados da empresa. O mês fecha na virada: a chave leva o mês corrente da partida. */
export function useCompanyMonths(companyId: number) {
  const { data: simulation } = useSimulationState();
  const month = simulation?.current_date?.slice(0, 7) ?? "";

  return useQuery({
    queryKey: companyKeys.months(companyId, month),
    queryFn: ({ signal }) => apiFetch<CompanyHistory>(`/api/companies/${companyId}/months`, { signal }),
    placeholderData: (previous) => previous,
  });
}
