import { useBanks } from "@/shared/hooks/queries/useBanks";
import { usePlayerId } from "@/shared/hooks/usePlayerId";

/** O banco de quem vê a tela; nulo enquanto a sala não chega ou o jogador não tem um. */
export function useOwnBank({ enabled }: { enabled: boolean }) {
  const playerId = usePlayerId();
  const { data } = useBanks({ enabled });
  return data?.banks.find((bank) => bank.owner_player_id === playerId) ?? null;
}
