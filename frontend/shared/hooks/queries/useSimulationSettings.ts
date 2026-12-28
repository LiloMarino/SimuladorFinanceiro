import { useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { applyRealtimeDelta } from "@/shared/lib/realtime/apply-realtime";
import { queryKeys } from "@/shared/lib/queryKeys";
import { useRealtime } from "@/shared/hooks/useRealtime";
import type { SimulationSettings } from "@/types";

/** Configuração da sala. As regras mudam para todos na hora, via simulation_settings_update, e o papel de quem vê, via role_update. */
export function useSimulationSettings({ enabled = true }: { enabled?: boolean } = {}) {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: queryKeys.simulationSettings(),
    queryFn: ({ signal }) => apiFetch<SimulationSettings>("/api/simulation/settings", { signal }),
    enabled,
  });

  const update = (changes: Partial<SimulationSettings>) =>
    applyRealtimeDelta<SimulationSettings>(queryClient, queryKeys.simulationSettings(), (current) => ({
      ...current,
      ...changes,
    }));

  useRealtime("simulation_settings_update", (simulation) => void update({ simulation }));
  // Qual preset vale e o que mudou nele chegam juntos de cada mudança de regras
  useRealtime("preset_applied_update", ({ applied }) => void update({ applied_preset: applied }));
  useRealtime("role_update", ({ role, permissions }) => void update({ role, permissions }));

  return query;
}
