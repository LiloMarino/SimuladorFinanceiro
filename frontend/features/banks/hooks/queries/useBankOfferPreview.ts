import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { bankKeys } from "@/shared/hooks/bank-keys";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import type { BankOfferPreview } from "@/types";

/** O que abrir o capital com `quotas` ações faz: o que entra, o controle do dono e a Basileia. */
export function useBankOfferPreview(bankId: number, quotas: number) {
  const queryClient = useQueryClient();
  const queryKey = bankKeys.offerPreview(bankId, quotas);

  useRealtime(
    `bank_offer_preview:${bankId}`,
    (event) => {
      if (event.quotas !== quotas) return;
      void applyRealtime<PreviewOutcome<BankOfferPreview>>(queryClient, queryKey, outcomeOfPreviewEvent(event));
    },
    quotas > 0,
  );

  const { data, ...query } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<BankOfferPreview>(`/api/banks/${bankId}/offer/preview?quotas=${quotas}`, { signal }),
    enabled: quotas > 0,
    placeholderData: keepPreviousData,
    staleTime: 0,
  });

  return { ...query, preview: data?.preview ?? undefined, refused: data?.refused ?? null };
}
