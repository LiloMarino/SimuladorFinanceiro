import { useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { bankKeys } from "@/shared/hooks/bank-keys";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { BankPanel } from "@/types";

/** O painel do banco, só do dono; a cada mudança o servidor entrega o painel novo. */
export function useBank(bankId: number) {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: bankKeys.panel(bankId),
    queryFn: ({ signal }) => apiFetch<BankPanel>(`/api/banks/${bankId}`, { signal }),
    staleTime: 0,
  });

  useRealtime(`bank_update:${bankId}`, (panel) => {
    void applyRealtime<BankPanel>(queryClient, bankKeys.panel(bankId), panel);
  });

  return query;
}
