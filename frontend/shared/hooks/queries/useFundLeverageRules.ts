import { useQuery } from "@tanstack/react-query";
import { fundKeys } from "@/shared/hooks/fund-keys";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import type { FundLeverageRules } from "@/types";

/** Os tipos de gestora e o limite de cada um, regra do jogo que vale a partida inteira. */
export function useFundLeverageRules() {
  return useQuery({
    queryKey: fundKeys.leverageRules(),
    queryFn: ({ signal }) => apiFetch<FundLeverageRules>("/api/funds/leverage-rules", { signal }),
    staleTime: Infinity,
  });
}
