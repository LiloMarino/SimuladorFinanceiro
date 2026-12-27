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
  const { data: room } = useBanks({ enabled: match?.simulation?.bank_enabled ?? false });
  // O que os bancos da sala mudam nas ofertas entra na chave: o aviso deles refaz a simulação
  const lenders = (room?.banks ?? [])
    .filter((bank) => bank.lends_to_players)
    .map((bank) => [bank.id, bank.player_discount, bank.credit, bank.basel].join(":"))
    .join("|");

  return useQuery({
    queryKey: queryKeys.loanQuote(accountKey, amount, termMonths, currentDate, bankId, lenders),
    queryFn: ({ signal }) =>
      apiFetch<LoanQuote>(
        `/api/credit/quote?amount=${amount}&term_months=${termMonths}${bankId === null ? "" : `&bank_id=${bankId}`}`,
        { signal, activeAccount: true },
      ),
    enabled,
    placeholderData: keepPreviousData,
  });
}
