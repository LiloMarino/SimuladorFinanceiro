import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { ChartDrawings } from "@/types";

/**
 * Grava a lista de desenhos do ativo: o PUT substitui a lista inteira e devolve a que ficou salva.
 * As gravações do mesmo ativo rodam em fila, na ordem em que foram pedidas: a última lista é a que fica.
 */
export function useSaveChartDrawings(ticker: string) {
  const queryClient = useQueryClient();
  const key = queryKeys.chartDrawings(ticker);

  return useMutation({
    mutationKey: key,
    scope: { id: `chart-drawings-${ticker}` },
    mutationFn: (drawings: ChartDrawings) =>
      apiFetch<ChartDrawings>(`/api/variable-income/${ticker}/drawings`, { method: "PUT", body: drawings }),
    // A lista salva já está na tela: o cache a recebe sem esperar a resposta
    onMutate: (drawings) => {
      queryClient.setQueryData<ChartDrawings>(key, drawings);
    },
    onSettled: () => {
      if (queryClient.isMutating({ mutationKey: key }) === 1) void queryClient.invalidateQueries({ queryKey: key });
    },
  });
}
