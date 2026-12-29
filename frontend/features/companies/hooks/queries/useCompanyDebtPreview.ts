import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import type { CompanyDebtPreview } from "@/types";
import { companyKeys } from "../company-keys";

/** A nota, a taxa e o juro do mês depois de emitir `volume` em debêntures por `termMonths` meses. */
export function useCompanyDebtPreview(companyId: number, volume: string | null, termMonths: number) {
  const queryClient = useQueryClient();
  const params = new URLSearchParams({ volume: volume ?? "", term_months: String(termMonths) }).toString();
  const queryKey = companyKeys.debtPreview(companyId, volume ?? "", termMonths);

  useRealtime(
    `company_debt_preview:${companyId}`,
    (event) => {
      if (Number(event.volume) !== Number(volume)) return;
      void applyRealtime<PreviewOutcome<CompanyDebtPreview>>(queryClient, queryKey, outcomeOfPreviewEvent(event));
    },
    volume !== null,
  );

  const { data, ...query } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<CompanyDebtPreview>(`/api/companies/${companyId}/debt/preview?${params}`, { signal }),
    enabled: volume !== null,
    placeholderData: keepPreviousData,
    staleTime: 0,
  });

  return { ...query, preview: data?.preview ?? undefined, refused: data?.refused ?? null };
}
