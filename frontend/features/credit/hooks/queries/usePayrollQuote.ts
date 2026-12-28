import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import type { PayrollQuote } from "@/types";
import { answersRequest } from "@/shared/lib/realtime/preview-request";

/** Simulação do consignado: parcela, juro travado, margem livre depois e o máximo por prazo. */
export function usePayrollQuote(amount: string, termMonths: number, { enabled = true }: { enabled?: boolean } = {}) {
  const { accountKey } = useActiveAccount();
  const queryClient = useQueryClient();
  const queryKey = queryKeys.payrollQuote(accountKey, amount, termMonths);

  useRealtime(
    "payroll_quote_preview:personal",
    (event) => {
      if (!answersRequest(event, { account: accountKey, amount, termMonths })) return;
      void applyRealtime<PreviewOutcome<PayrollQuote>>(queryClient, queryKey, outcomeOfPreviewEvent(event));
    },
    enabled,
  );

  const { data, ...query } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<PayrollQuote>(`/api/credit/payroll/quote?amount=${amount}&term_months=${termMonths}`, {
        signal,
        activeAccount: true,
      }),
    enabled,
    placeholderData: keepPreviousData,
    staleTime: 0,
  });

  return { ...query, preview: data?.preview ?? undefined, refused: data?.refused ?? null };
}
