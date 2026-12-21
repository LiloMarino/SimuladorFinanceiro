import { displayMoneyCompact, displayNumber } from "@/shared/lib/utils/display";
import type { Achievement, AchievementCategory, AchievementCode } from "@/types";

export type AchievementProgress = NonNullable<Achievement["progress"]>;

/** O que o aviso de conquista entrega à tela de conquistas: os códigos a mostrar e marcar na lista. */
export type AchievementsLocationState = { highlightCodes: AchievementCode[] };

export const CATEGORY_LABELS: Record<AchievementCategory, string> = {
  FIRST_STEPS: "Primeiros passos",
  WEALTH: "Patrimônio",
  MARKET: "Mercado",
  MATCH: "Partida",
  SECRET: "Secretas",
};

// A cor de cada categoria vive nos tokens `--cat-*` do index.css
export const CATEGORY_COLORS: Record<AchievementCategory, string> = {
  FIRST_STEPS: "var(--cat-first)",
  WEALTH: "var(--cat-wealth)",
  MARKET: "var(--cat-market)",
  MATCH: "var(--cat-match)",
  SECRET: "var(--cat-secret)",
};

/** "R$ 642 mil de R$ 1 mi", "5 de 12 meses". */
export function displayProgress({ current, goal, unit }: AchievementProgress) {
  switch (unit) {
    case "BRL":
      return `${displayMoneyCompact(current)} de ${displayMoneyCompact(goal)}`;
    case "COUNT":
      return `${displayNumber(current, 0)} de ${displayNumber(goal, 0)}`;
    case "MONTHS":
      return `${displayNumber(current, 0)} de ${displayNumber(goal, 0)} meses`;
    case "DAYS":
      return `${displayNumber(current, 0)} de ${displayNumber(goal, 0)} dias`;
    case "POINTS":
      return `${displayNumber(current, 0)} de ${displayNumber(goal, 0)} pontos`;
  }
}
