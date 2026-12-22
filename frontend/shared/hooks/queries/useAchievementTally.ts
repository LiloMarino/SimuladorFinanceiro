import { tallyAchievements } from "@/shared/lib/achievements";
import { useAchievements } from "./useAchievements";

/** O placar do jogo base ("12 de 62") e se há conquista, de qualquer categoria, que o jogador ainda não viu. */
export function useAchievementTally() {
  const { data } = useAchievements();
  if (!data) return undefined;

  return {
    ...tallyAchievements(data).base,
    hasNew: data.some((a) => a.unlock?.is_new),
  };
}
