import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import { companyKeys } from "../company-keys";

/** O indicado aceita ou recusa o comando da empresa. */
export function useAnswerCompanyAssemblyInvite(companyId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (accept: boolean) =>
      apiFetch<void>(`/api/companies/${companyId}/assembly/${accept ? "acceptance" : "refusal"}`, { method: "POST" }),
    onSettled: () => void queryClient.invalidateQueries({ queryKey: companyKeys.all() }),
    onError: (err) => toastApiError(err),
  });
}
