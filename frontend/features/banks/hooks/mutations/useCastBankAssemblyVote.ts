import { useMutation, useQueryClient } from "@tanstack/react-query";
import { bankKeys } from "@/shared/hooks/bank-keys";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { FundAssemblyVoteRequest } from "@/types";

/** Vota na assembleia do banco. */
export function useCastBankAssemblyVote(bankId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: FundAssemblyVoteRequest) =>
      apiFetch<void>(`/api/banks/${bankId}/assembly/vote`, { method: "PUT", body: request }),
    onSettled: () =>
      void Promise.all([
        queryClient.invalidateQueries({ queryKey: bankKeys.all() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() }),
      ]),
    onError: (err) => toastApiError(err),
  });
}
