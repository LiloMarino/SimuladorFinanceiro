import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { bankKeys } from "@/shared/hooks/bank-keys";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import type { BankBuybackPreview } from "@/types";

/** O que recomprar `quantity` ações a até `maxPrice` (decimal em string) faz: o custo, o que o banco pode gastar e a Basileia. */
export function useBankBuybackPreview(bankId: number, quantity: number, maxPrice: string) {
  const queryClient = useQueryClient();
  const queryKey = bankKeys.buybackPreview(bankId, quantity, maxPrice);
  const active = quantity > 0 && Number(maxPrice) > 0;

  useRealtime(
    `bank_buyback_preview:${bankId}`,
    (event) => {
      if (event.quantity !== quantity || Number(event.max_price) !== Number(maxPrice)) return;
      void applyRealtime<PreviewOutcome<BankBuybackPreview>>(queryClient, queryKey, outcomeOfPreviewEvent(event));
    },
    active,
  );

  const { data, ...query } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<BankBuybackPreview>(
        `/api/banks/${bankId}/buyback/preview?quantity=${quantity}&max_price=${maxPrice}`,
        { signal },
      ),
    enabled: active,
    placeholderData: keepPreviousData,
    staleTime: 0,
  });

  return { ...query, preview: data?.preview ?? undefined, refused: data?.refused ?? null };
}
