import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { BankIdentity } from "@/types";

/** O banco salvo no perfil; nulo enquanto o jogador não salvou um. */
export function useMyBank() {
  return useQuery({
    queryKey: queryKeys.myBank(),
    queryFn: ({ signal }) => apiFetch<BankIdentity | null>("/api/settings/bank", { signal }),
  });
}
