import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import type { PrepaymentPreview } from "@/types";
import { answersRequest } from "@/shared/lib/realtime/preview-request";

/** As duas formas de amortizar, a quitação e o caixa, para o valor digitado. */
export function usePrepaymentPreview(loanId: string, amount: string) {
  const { accountKey } = useActiveAccount();
  const queryClient = useQueryClient();
  const queryKey = queryKeys.prepaymentPreview(accountKey, loanId, amount);

  useRealtime(`prepayment_preview:${loanId}`, (event) => {
    if (!answersRequest(event, { account: accountKey, amount })) return;
    void applyRealtime<PreviewOutcome<PrepaymentPreview>>(queryClient, queryKey, outcomeOfPreviewEvent(event));
  });

  const { data, ...query } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<PrepaymentPreview>(`/api/credit/loans/${loanId}/prepayment?amount=${amount}`, {
        signal,
        activeAccount: true,
      }),
    placeholderData: keepPreviousData,
    staleTime: 0,
  });

  return { ...query, preview: data?.preview ?? undefined, refused: data?.refused ?? null };
}
