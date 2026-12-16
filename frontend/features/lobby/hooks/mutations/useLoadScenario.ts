import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { ScenarioLoadResponse, SimulationSettings } from "@/types";

export function useLoadScenario() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (scenarioId: number) =>
      apiFetch<ScenarioLoadResponse>(`/api/scenarios/${scenarioId}/load`, { method: "POST" }),
    onSuccess: ({ settings }) => {
      // O cenário troca o preset: as regras passam a vir dele
      queryClient.setQueryData<SimulationSettings>(
        queryKeys.simulationSettings(),
        (prev) => prev && { ...prev, simulation: settings, applied_preset: null },
      );
    },
    onError: (err) => toastApiError(err),
  });
}
