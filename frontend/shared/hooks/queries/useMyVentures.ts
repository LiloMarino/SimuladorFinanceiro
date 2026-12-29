import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { MyVentures } from "@/types";

/** Os negócios que o jogador comanda e o que ele ainda pode fundar. */
export function useMyVentures({ enabled = true }: { enabled?: boolean } = {}) {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: queryKeys.myVentures(),
    queryFn: ({ signal }) => apiFetch<MyVentures>("/api/ventures/mine", { signal }),
    staleTime: 0,
    enabled,
  });

  useRealtime(
    "my_ventures_update",
    (ventures) => {
      void applyRealtime<MyVentures>(queryClient, queryKeys.myVentures(), ventures);
    },
    enabled,
  );

  return query;
}
