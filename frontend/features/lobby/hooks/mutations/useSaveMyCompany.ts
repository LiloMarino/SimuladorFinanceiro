import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { CompanyIdentity } from "@/types";

/** Grava a empresa no perfil do jogador. */
export function useSaveMyCompany() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (body: CompanyIdentity) => apiFetch<CompanyIdentity>("/api/settings/company", { method: "PUT", body }),
    onSuccess: (saved) => queryClient.setQueryData(queryKeys.myCompany(), saved),
  });
}
