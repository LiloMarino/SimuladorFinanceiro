import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { HeldTickers } from "@/types";

const tickerSet = ({ tickers }: HeldTickers): ReadonlySet<string> => new Set(tickers);
const NONE: ReadonlySet<string> = new Set();

/**
 * Os ativos que o jogador tem na conta pessoal, o que decide se uma manchete é da carteira dele.
 * A lista nova chega por `held_tickers_update` quando um ativo entra na carteira ou sai dela.
 */
export function useHeldTickers() {
  const queryClient = useQueryClient();

  useRealtime("held_tickers_update", (held) => {
    void applyRealtime<HeldTickers>(queryClient, queryKeys.heldTickers(), held);
  });

  const { data } = useQuery({
    queryKey: queryKeys.heldTickers(),
    queryFn: ({ signal }) => apiFetch<HeldTickers>("/api/portfolio/held-tickers", { signal }),
    select: tickerSet,
  });
  return data ?? NONE;
}
