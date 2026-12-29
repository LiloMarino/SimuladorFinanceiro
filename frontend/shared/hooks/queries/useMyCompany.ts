import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { CompanyIdentity } from "@/types";

/** A empresa salva no perfil; nula enquanto o jogador não salvou uma. */
export function useMyCompany() {
  return useQuery({
    queryKey: queryKeys.myCompany(),
    queryFn: ({ signal }) => apiFetch<CompanyIdentity | null>("/api/settings/company", { signal }),
  });
}
