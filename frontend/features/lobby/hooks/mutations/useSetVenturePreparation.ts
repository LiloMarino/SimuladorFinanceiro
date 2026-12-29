import { useMutation } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import type { Preparations, VenturePreparationRequest } from "@/types";

/** Liga ou desliga o "Fundar no 1º dia" do banco ou da empresa; quem atualiza a lista é o evento preparations_update. */
export function useSetVenturePreparation() {
  return useMutation({
    mutationFn: (body: VenturePreparationRequest) =>
      apiFetch<Preparations>("/api/simulation/players/me/venture-preparation", { method: "PUT", body }),
  });
}
