import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { CompanyContracts, SupplyContractRequest } from "@/types";
import { companyKeys } from "../company-keys";

/** Propõe um contrato a outra empresa da sala; o servidor devolve a lista com a proposta enviada. */
export function useProposeSupplyContract(companyId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: SupplyContractRequest) =>
      apiFetch<CompanyContracts>(`/api/companies/${companyId}/contracts`, { method: "POST", body: request }),
    onSuccess: (contracts) => queryClient.setQueryData(companyKeys.contracts(companyId), contracts),
    onError: (err) => toastApiError(err),
  });
}

/** O que o dono faz com um contrato: aceitar ou recusar a proposta recebida, retirar a enviada (também um `refuse`) ou romper o que está em vigor. */
export type SupplyContractAction = "accept" | "refuse" | "break";

/** Responde a uma proposta ou rompe um contrato; o servidor devolve a lista já com a mudança. */
export function useSupplyContractAction(companyId: number, action: SupplyContractAction) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (contractId: number) =>
      apiFetch<CompanyContracts>(`/api/companies/${companyId}/contracts/${contractId}/${action}`, { method: "POST" }),
    onSuccess: (contracts) => queryClient.setQueryData(companyKeys.contracts(companyId), contracts),
    onError: (err) => toastApiError(err),
  });
}
