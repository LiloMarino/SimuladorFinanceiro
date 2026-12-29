import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { DebugCommandResult } from "@/types";

export function useRunDebugCommand() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (line: string) =>
      apiFetch<DebugCommandResult>("/api/debug/command", { method: "POST", body: { line } }),
    // O comando muda a partida e as conquistas: as escolhas do catálogo (títulos, partidos,
    // jogadores), a lista de conquistas e as notas de risco voltam a ser lidas
    onSuccess: () =>
      Promise.all([
        queryClient.invalidateQueries({ queryKey: queryKeys.debugCommands() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.achievements() }),
        queryClient.invalidateQueries({ queryKey: queryKeys.stockGrades() }),
      ]),
  });
}
