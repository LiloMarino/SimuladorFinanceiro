import { useQuery, useQueryClient } from "@tanstack/react-query";
import { bankKeys } from "@/shared/hooks/bank-keys";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { BankShares } from "@/types";

/** As ações de um banco como quem consulta as vê; a cada mudança o servidor entrega o painel novo. */
export function useBankShares(bankId: number) {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: bankKeys.shares(bankId),
    queryFn: ({ signal }) => apiFetch<BankShares>(`/api/banks/${bankId}/shares`, { signal }),
    staleTime: 0,
  });

  useRealtime(`bank_shares_update:${bankId}`, (shares) => {
    void applyRealtime<BankShares>(queryClient, bankKeys.shares(bankId), shares);
  });

  return query;
}
