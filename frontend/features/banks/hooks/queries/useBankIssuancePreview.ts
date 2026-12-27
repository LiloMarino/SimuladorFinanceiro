import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { bankKeys } from "@/shared/hooks/bank-keys";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import type { BankIssuancePreview } from "@/types";

/** O que a emissão de `quotas` ações faz: o que entra, o controle do dono e a Basileia depois. */
export function useBankIssuancePreview(bankId: number, quotas: number) {
  const queryClient = useQueryClient();
  const queryKey = bankKeys.issuancePreview(bankId, quotas);

  useRealtime(
    `bank_issuance_preview:${bankId}`,
    (event) => {
      if (event.quotas !== quotas) return;
      void applyRealtime<PreviewOutcome<BankIssuancePreview>>(queryClient, queryKey, outcomeOfPreviewEvent(event));
    },
    quotas > 0,
  );

  const { data, ...query } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<BankIssuancePreview>(`/api/banks/${bankId}/issuance/preview?quotas=${quotas}`, { signal }),
    enabled: quotas > 0,
    placeholderData: keepPreviousData,
    staleTime: 0,
  });

  return { ...query, preview: data?.preview ?? undefined, refused: data?.refused ?? null };
}
