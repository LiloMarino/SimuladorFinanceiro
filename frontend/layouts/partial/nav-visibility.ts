import type { NavItem, SimulationData } from "@/types";
import { hasGoal, hasIndependenceGoal, hasProfessions } from "@/shared/lib/game-types";

type NavMatch = Pick<
  SimulationData,
  | "game_type"
  | "salary_mode"
  | "life_enabled"
  | "government_enabled"
  | "funds_enabled"
  | "bank_enabled"
  | "company_enabled"
  | "derivatives_enabled"
>;

/** Se o item do menu aparece na partida em andamento. */
export function isNavItemVisible(item: NavItem, match: NavMatch | null | undefined, showDebugTools: boolean) {
  if (item.debugOnly && !showDebugTools) return false;
  if (!match) return !item.goalOnly && !item.professionsOnly && !item.expansion && !item.derivativesOnly;

  const expansionOn = {
    government: match.government_enabled,
    funds: match.funds_enabled,
    life: match.life_enabled,
    bank: match.bank_enabled,
    company: match.company_enabled,
  };
  return (
    (!item.goalOnly || hasGoal(match.game_type)) &&
    (!item.professionsOnly || hasProfessions(match)) &&
    (!item.outsideIndependence || !hasIndependenceGoal(match.game_type)) &&
    (!item.expansion || [item.expansion].flat().some((key) => expansionOn[key])) &&
    (!item.derivativesOnly || match.derivatives_enabled)
  );
}
