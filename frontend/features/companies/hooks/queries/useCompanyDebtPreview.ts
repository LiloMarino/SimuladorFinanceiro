import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { useSimulationState } from "@/shared/hooks/queries/useSimulationState";
import type { CompanyDebtPreview } from "@/types";
import { companyKeys } from "../company-keys";

/** A nota, a taxa e o juro do mês depois de emitir `volume` em debêntures por `termMonths` meses. */
export function useCompanyDebtPreview(companyId: number, volume: string | null, termMonths: number) {
  const { data: simulation } = useSimulationState();
  const params = new URLSearchParams({ volume: volume ?? "", term_months: String(termMonths) }).toString();

  return useQuery({
    queryKey: companyKeys.debtPreview(companyId, volume ?? "", termMonths, simulation?.current_date ?? ""),
    queryFn: ({ signal }) =>
      apiFetch<CompanyDebtPreview>(`/api/companies/${companyId}/debt/preview?${params}`, { signal }),
    enabled: volume !== null,
    placeholderData: (previous) => previous,
  });
}
