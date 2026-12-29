import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import type { CompanyPlanPreview, CompanyPlanRequest } from "@/types";
import { samePlan } from "../../lib/company-plan";
import { companyKeys } from "../company-keys";

/** O que o plano venderia e lucraria no mês de hoje; nula enquanto o plano não está completo. */
export function useCompanyPlanPreview(companyId: number, plan: CompanyPlanRequest | null) {
  const queryClient = useQueryClient();
  const params =
    plan === null
      ? ""
      : new URLSearchParams({
          price: String(plan.price),
          production: String(plan.production),
          quality_budget: String(plan.quality_budget),
          payout: String(plan.payout),
        }).toString();
  const queryKey = companyKeys.planPreview(companyId, params);

  useRealtime(
    `company_plan_preview:${companyId}`,
    (event) => {
      if (plan === null || !samePlan(event.request, plan)) return;
      void applyRealtime<PreviewOutcome<CompanyPlanPreview>>(queryClient, queryKey, outcomeOfPreviewEvent(event));
    },
    plan !== null,
  );

  const { data, ...query } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<CompanyPlanPreview>(`/api/companies/${companyId}/plan-preview?${params}`, { signal }),
    enabled: plan !== null,
    placeholderData: keepPreviousData,
    staleTime: 0,
  });

  return { ...query, preview: data?.preview ?? undefined, refused: data?.refused ?? null };
}
