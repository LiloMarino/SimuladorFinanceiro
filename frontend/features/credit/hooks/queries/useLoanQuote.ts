import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { useBanks } from "@/shared/hooks/queries/useBanks";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useSimulation } from "@/shared/hooks/useSimulation";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { LoanQuote } from "@/types";

/**
 * Simulação do empréstimo: parcela, juro, cronograma, a nota projetada e a oferta de cada banco da sala.
 * O valor vai em reais, como texto; `bankId` é o banco que a simulação detalha, nulo no crédito comum.
 */
export function useLoanQuote(
  amount: string,
  termMonths: number,
  currentDate: string,
  { enabled = true, bankId = null }: { enabled?: boolean; bankId?: number | null } = {},
) {
  const { accountKey } = useActiveAccount();
  const { simulation: match } = useSimulation();
  // O aviso dos bancos refaz a simulação: as notas que cada um atende mudam sem mudar o resumo da sala
  const { dataUpdatedAt: banksUpdatedAt } = useBanks({ enabled: match?.simulation?.bank_enabled ?? false });

  return useQuery({
    queryKey: queryKeys.loanQuote(accountKey, amount, termMonths, currentDate, bankId, banksUpdatedAt),
    queryFn: ({ signal }) =>
      apiFetch<LoanQuote>(
        `/api/credit/quote?amount=${amount}&term_months=${termMonths}${bankId === null ? "" : `&bank_id=${bankId}`}`,
        { signal, activeAccount: true },
      ),
    enabled,
    placeholderData: keepPreviousData,
  });
}
