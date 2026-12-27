import { useMutation, useQueryClient } from "@tanstack/react-query";
import { bankKeys } from "@/shared/hooks/bank-keys";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { toastApiError } from "@/shared/notifications/toast-api-error";

/** O indicado aceita ou recusa o comando do banco. */
export function useAnswerBankAssemblyInvite(bankId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (accept: boolean) =>
      apiFetch<void>(`/api/banks/${bankId}/assembly/${accept ? "acceptance" : "refusal"}`, { method: "POST" }),
    onSettled: () => void queryClient.invalidateQueries({ queryKey: bankKeys.all() }),
    onError: (err) => toastApiError(err),
  });
}
