import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { FundAssemblyConveneRequest } from "@/types";
import { companyKeys } from "../company-keys";

/** Convoca a assembleia que troca o dono da empresa. */
export function useConveneCompanyAssembly(companyId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: FundAssemblyConveneRequest) =>
      apiFetch<void>(`/api/companies/${companyId}/assembly`, { method: "POST", body: request }),
    onSettled: () =>
      void Promise.all([
        queryClient.invalidateQueries({ queryKey: companyKeys.all() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() }),
      ]),
    onError: (err) => toastApiError(err),
  });
}
