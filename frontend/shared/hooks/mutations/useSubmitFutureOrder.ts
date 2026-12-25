import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { revalidateDerivativeOrder } from "@/shared/lib/simulation-cache";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { DerivativePositions, FutureContractOrderRequest } from "@/types";

/** Ordem a mercado de um contrato futuro; contra a posição aberta, ela fecha primeiro. */
export function useSubmitFutureOrder({ activeAccount = false }: { activeAccount?: boolean } = {}) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (order: FutureContractOrderRequest) =>
      apiFetch<DerivativePositions>("/api/derivatives/futures/orders", { method: "POST", body: order, activeAccount }),
    onSettled: () => void revalidateDerivativeOrder(queryClient),
    onError: (err) => toastApiError(err),
  });
}
