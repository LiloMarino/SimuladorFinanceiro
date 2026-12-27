import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { useSimulationState } from "@/shared/hooks/queries/useSimulationState";
import type { CompanyPlanPreview, CompanyPlanRequest } from "@/types";
import { companyKeys } from "../company-keys";

/** O que o plano venderia e lucraria no mês de hoje; nula enquanto o plano não está completo. */
export function useCompanyPlanPreview(companyId: number, plan: CompanyPlanRequest | null) {
  const { data: simulation } = useSimulationState();
  const params =
    plan === null
      ? ""
      : new URLSearchParams({
          price: String(plan.price),
          production: String(plan.production),
          quality_budget: String(plan.quality_budget),
          payout: String(plan.payout),
        }).toString();

  return useQuery({
    queryKey: companyKeys.planPreview(companyId, params, simulation?.current_date ?? ""),
    queryFn: ({ signal }) =>
      apiFetch<CompanyPlanPreview>(`/api/companies/${companyId}/plan-preview?${params}`, { signal }),
    enabled: plan !== null,
    placeholderData: (previous) => previous,
  });
}
