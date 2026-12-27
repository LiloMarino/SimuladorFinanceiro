import { useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { bankKeys } from "@/shared/hooks/bank-keys";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { BankRoom } from "@/types";

/** Os bancos da sala e o que vale para quem quer fundar um; o servidor entrega a sala nova por `banks_list_update`. */
export function useBanks({ enabled = true }: { enabled?: boolean } = {}) {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: bankKeys.room(),
    queryFn: ({ signal }) => apiFetch<BankRoom>("/api/banks", { signal }),
    staleTime: 0,
    enabled,
  });

  useRealtime(
    "banks_list_update",
    (room) => {
      void applyRealtime<BankRoom>(queryClient, bankKeys.room(), room);
    },
    enabled,
  );

  return query;
}
