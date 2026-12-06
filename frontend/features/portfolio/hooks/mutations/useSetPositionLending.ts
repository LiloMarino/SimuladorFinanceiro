import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { applyRealtimeDelta } from "@/shared/lib/realtime/apply-realtime";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { PortfolioState, Position, PositionLendingRequest } from "@/types";

/** Liga o empréstimo das ações de uma posição ou pede a devolução; a posição devolvida entra no cache da carteira. */
export function useSetPositionLending(ticker: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (body: PositionLendingRequest) =>
      apiFetch<Position>(`/api/portfolio/positions/${ticker}/lending`, { method: "PUT", body }),
    onSuccess: ({ lending }) => {
      void applyRealtimeDelta<PortfolioState>(queryClient, queryKeys.portfolioOf("personal"), (portfolio) => ({
        ...portfolio,
        variable_income: portfolio.variable_income.map((p) => (p.ticker === ticker ? { ...p, lending } : p)),
      }));
      void applyRealtimeDelta<Position>(queryClient, queryKeys.portfolioPosition("personal", ticker), (position) => ({
        ...position,
        lending,
      }));
    },
    onError: (err) => toastApiError(err),
  });
}
