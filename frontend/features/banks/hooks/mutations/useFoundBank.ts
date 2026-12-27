import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { bankKeys } from "@/shared/hooks/bank-keys";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { BankFoundRequest, BankPanel } from "@/types";

/** Funda o banco com o capital que sai da carteira pessoal; devolve o painel do banco novo. */
export function useFoundBank() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: BankFoundRequest) => apiFetch<BankPanel>("/api/banks", { method: "POST", body: request }),
    // A sala é relida antes de abrir o painel: ele só abre para o banco que a lista dá como seu
    onSuccess: async (panel) => {
      queryClient.setQueryData(bankKeys.panel(panel.id), panel);
      await queryClient.invalidateQueries({ queryKey: bankKeys.room() });
    },
    onSettled: () => void queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() }),
    onError: (err) => toastApiError(err),
  });
}
