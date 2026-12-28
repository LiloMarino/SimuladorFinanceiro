import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import type { LoanQuote } from "@/types";
import { answersRequest } from "@/shared/lib/realtime/preview-request";

/**
 * Simulação do empréstimo: parcela, juro, cronograma, a nota projetada e a oferta de cada banco da sala.
 * O valor vai em reais, como texto; `bankId` é o banco que a simulação detalha, nulo no crédito comum.
 */
export function useLoanQuote(
  amount: string,
  termMonths: number,
  { enabled = true, bankId = null }: { enabled?: boolean; bankId?: number | null } = {},
) {
  const { accountKey } = useActiveAccount();
  const queryClient = useQueryClient();
  const queryKey = queryKeys.loanQuote(accountKey, amount, termMonths, bankId);

  useRealtime(
    `loan_quote_preview:${bankId ?? "common"}`,
    (event) => {
      if (!answersRequest(event, { account: accountKey, amount, termMonths, bankId })) return;
      void applyRealtime<PreviewOutcome<LoanQuote>>(queryClient, queryKey, outcomeOfPreviewEvent(event));
    },
    enabled,
  );

  const { data, ...query } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<LoanQuote>(
        `/api/credit/quote?amount=${amount}&term_months=${termMonths}${bankId === null ? "" : `&bank_id=${bankId}`}`,
        { signal, activeAccount: true },
      ),
    enabled,
    placeholderData: keepPreviousData,
    staleTime: 0,
  });

  return { ...query, preview: data?.preview ?? undefined, refused: data?.refused ?? null };
}
