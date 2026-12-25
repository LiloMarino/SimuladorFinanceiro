import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { revalidateDerivativeOrder } from "@/shared/lib/simulation-cache";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { DerivativePositions, OptionOrderRequest } from "@/types";

/** Ordem a mercado de uma opção; contra a posição aberta, ela fecha primeiro. */
export function useSubmitOptionOrder({ activeAccount = false }: { activeAccount?: boolean } = {}) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (order: OptionOrderRequest) =>
      apiFetch<DerivativePositions>("/api/derivatives/options/orders", { method: "POST", body: order, activeAccount }),
    onSettled: () => void revalidateDerivativeOrder(queryClient),
    onError: (err) => toastApiError(err),
  });
}
