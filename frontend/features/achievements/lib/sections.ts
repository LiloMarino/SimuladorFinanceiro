import { CATEGORY_LABELS, CATEGORY_ORDER } from "@/shared/lib/achievements";
import type { Achievement } from "@/types";
import { progressFraction } from "./format";

/** Só entra em "Perto de desbloquear" quem já cumpriu um quarto da meta. */
const NEAR_MIN_FRACTION = 0.25;
const NEAR_LIMIT = 3;

/** Id da seção de uma categoria: o índice do painel rola até ela. */
export const achievementSectionId = (category: Achievement["category"]) => `achievements-${category.toLowerCase()}`;

/** Quão perto da meta uma bloqueada está; sem meta, fica depois de todas. */
const closeness = (a: Achievement) => (a.progress ? progressFraction(a.progress) : -1);

/** Desbloqueadas primeiro, da mais recente à mais antiga; depois as bloqueadas, da mais perto da meta à mais longe. */
function compareWithinSection(a: Achievement, b: Achievement) {
  if (a.unlock && b.unlock) return b.unlock.unlocked_at.localeCompare(a.unlock.unlocked_at);
  if (a.unlock || b.unlock) return a.unlock ? -1 : 1;
  return closeness(b) - closeness(a);
}

export type AchievementSection = {
  category: Achievement["category"];
  /** Todas as conquistas da categoria, já na ordem da seção */
  all: Achievement[];
  unlocked: number;
};

/** Uma seção por categoria, na ordem da tela; categoria sem conquista não vira seção. */
export function buildSections(achievements: Achievement[]): AchievementSection[] {
  return CATEGORY_ORDER.flatMap((category) => {
    const all = achievements.filter((a) => a.category === category).sort(compareWithinSection);
    return all.length === 0 ? [] : [{ category, all, unlocked: all.filter((a) => a.unlock).length }];
  });
}

/** A busca olha nome, descrição e o nome da categoria. */
export function matchesSearch(achievement: Achievement, search: string) {
  const query = search.trim().toLowerCase();
  if (!query) return true;
  return [achievement.name, achievement.description, CATEGORY_LABELS[achievement.category]].some((text) =>
    text?.toLowerCase().includes(query),
  );
}

/** As bloqueadas com um quarto da meta ou mais, da mais adiantada para a menos, no máximo três. */
export function nearAchievements(achievements: Achievement[]) {
  return achievements
    .flatMap((a) =>
      !a.unlock && a.progress && progressFraction(a.progress) >= NEAR_MIN_FRACTION
        ? [{ ...a, progress: a.progress }]
        : [],
    )
    .sort((a, b) => progressFraction(b.progress) - progressFraction(a.progress))
    .slice(0, NEAR_LIMIT);
}
