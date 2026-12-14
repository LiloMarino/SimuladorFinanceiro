import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { MonteCarloConfigRequest, MonteCarloStatus } from "@/types";

/** Inicia a rodada de futuros; o erro fica com a tela de configuração, que o mostra no lugar do botão. */
export function useStartMonteCarlo() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (config: MonteCarloConfigRequest) =>
      apiFetch<MonteCarloStatus>("/api/monte-carlo", { method: "POST", body: config }),
    onSuccess: (status) => {
      queryClient.setQueryData(queryKeys.monteCarloStatus(), status);
    },
  });
}
