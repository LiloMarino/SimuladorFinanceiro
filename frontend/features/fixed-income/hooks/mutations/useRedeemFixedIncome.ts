import { useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { FixedIncomeRedemption, RedeemFixedIncomeRequest } from "@/types";

const BROKEN_BANK_TOAST_MS = 15_000;

export function useRedeemFixedIncome(assetId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (body: RedeemFixedIncomeRequest) =>
      apiFetch<FixedIncomeRedemption>(`/api/fixed-income/${assetId}/redeem`, {
        method: "POST",
        body,
        activeAccount: true,
      }),
    onSuccess: ({ message }) => {
      // O banco que quebra no pedido explica o que houve num aviso que acompanha a troca de tela
      if (message) toast.warning(message, { duration: BROKEN_BANK_TOAST_MS });
      void queryClient.invalidateQueries({ queryKey: queryKeys.portfolio() });
      void queryClient.invalidateQueries({ queryKey: queryKeys.simulationState() });
      void queryClient.invalidateQueries({ queryKey: queryKeys.fixedIncomeAsset(assetId) });
    },
    onError: (err) => toastApiError(err),
  });
}
