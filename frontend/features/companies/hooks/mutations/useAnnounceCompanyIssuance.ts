import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { FundIssuanceRequest } from "@/types";
import { companyKeys } from "../company-keys";

/** Anuncia uma emissão de ações ao patrimônio por ação do dia. */
export function useAnnounceCompanyIssuance(companyId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: FundIssuanceRequest) =>
      apiFetch<void>(`/api/companies/${companyId}/issuance`, { method: "POST", body: request }),
    onSettled: () =>
      void Promise.all([
        queryClient.invalidateQueries({ queryKey: companyKeys.all() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.ventureOffers() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() }),
      ]),
    onError: (err) => toastApiError(err),
  });
}
