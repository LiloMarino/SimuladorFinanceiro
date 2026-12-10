import { useAuth } from "./useAuth";

/** O id com que a partida identifica o jogador da conta; nulo sem partida ou antes de a conta entrar nela. */
export function usePlayerId(): number | null {
  const { session } = useAuth();
  return session?.player_id ?? null;
}
