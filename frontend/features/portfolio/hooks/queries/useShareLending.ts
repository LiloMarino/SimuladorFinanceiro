import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { ShareLending } from "@/types";

/** Se as ações do jogador ficam disponíveis para aluguel a quem vende a descoberto. */
export function useShareLending() {
  return useQuery({
    queryKey: queryKeys.shareLending(),
    queryFn: ({ signal }) => apiFetch<ShareLending>("/api/settings/share-lending", { signal }),
  });
}
