import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { FundAssemblyVoteRequest } from "@/types";
import { companyKeys } from "../company-keys";

/** Vota na assembleia da empresa. */
export function useCastCompanyAssemblyVote(companyId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: FundAssemblyVoteRequest) =>
      apiFetch<void>(`/api/companies/${companyId}/assembly/vote`, { method: "PUT", body: request }),
    onSettled: () =>
      void Promise.all([
        queryClient.invalidateQueries({ queryKey: companyKeys.all() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() }),
      ]),
    onError: (err) => toastApiError(err),
  });
}
