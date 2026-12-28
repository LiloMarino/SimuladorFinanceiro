import { useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { applyRealtimeDelta } from "@/shared/lib/realtime/apply-realtime";
import { queryKeys } from "@/shared/lib/queryKeys";
import { useRealtime } from "@/shared/hooks/useRealtime";
import type { RoomPlayer } from "@/types";

/** Jogadores conectados à sala com a cor, a equipe, a profissão e o papel de cada um, mantido vivo via player_join/player_exit/player_color/player_team/player_profession/player_activity/player_role/player_bot. */
export function useRoomPlayers() {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: queryKeys.simulationPlayers(),
    queryFn: ({ signal }) => apiFetch<RoomPlayer[]>("/api/simulation/players", { signal }),
  });

  const update = (merge: (players: RoomPlayer[]) => RoomPlayer[]) =>
    applyRealtimeDelta<RoomPlayer[]>(queryClient, queryKeys.simulationPlayers(), merge);
  const replace = (player: RoomPlayer, nickname = player.nickname) =>
    update((players) => players.map((current) => (current.nickname === nickname ? player : current)));

  useRealtime("player_join", (player) => {
    void update((players) =>
      players.some((current) => current.nickname === player.nickname) ? players : [...players, player],
    );
  });
  useRealtime("player_exit", ({ nickname }) => {
    void update((players) => players.filter((player) => player.nickname !== nickname));
  });
  useRealtime("player_color", (player) => void replace(player));
  useRealtime("player_team", (player) => void replace(player));
  useRealtime("player_profession", (player) => void replace(player));
  useRealtime("player_activity", (player) => void replace(player));
  useRealtime("player_role", (player) => void replace(player));
  // Configurar um bot pode trocar o nome: previous_nickname diz qual cartão substituir
  useRealtime("player_bot", ({ previous_nickname, ...player }) => {
    void replace(player, previous_nickname ?? player.nickname);
  });

  return query;
}
