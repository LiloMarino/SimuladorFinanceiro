import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { BankIdentity } from "@/types";

/** Grava o banco no perfil do jogador. */
export function useSaveMyBank() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (body: BankIdentity) => apiFetch<BankIdentity>("/api/settings/bank", { method: "PUT", body }),
    onSuccess: (saved) => queryClient.setQueryData(queryKeys.myBank(), saved),
  });
}
