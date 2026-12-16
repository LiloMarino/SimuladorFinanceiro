import { displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import type { MedalCondition, MedalStep, MedalTier } from "@/types";

export const MEDAL_LABEL: Record<MedalTier, string> = { BRONZE: "Bronze", SILVER: "Prata", GOLD: "Ouro" };

/** Cor do ícone de cada medalha */
export const MEDAL_CLASS: Record<MedalTier, string> = {
  BRONZE: "text-warning",
  SILVER: "text-muted-foreground",
  GOLD: "text-trophy",
};

/** A condição como o jogador lê: "patrimônio acima de R$ 100.000", "bater o CDI" */
export function medalConditionText(condition: MedalCondition): string {
  switch (condition.kind) {
    case "NETWORTH_ABOVE":
      return `patrimônio acima de ${displayMoneyWhole(condition.value ?? "0")}`;
    case "BEATS_CDI":
      return "bater o CDI";
    case "MAX_DRAWDOWN_BELOW":
      return `queda máxima de até ${displayPercent(condition.value ?? "0", 0)}`;
  }
}

/** O degrau inteiro numa frase: todas as condições juntas */
export function medalStepText(step: MedalStep): string {
  const parts = step.conditions.map(medalConditionText);
  const last = parts.pop() ?? "";
  const text = parts.length > 0 ? `${parts.join(", ")} e ${last}` : last;
  return text.charAt(0).toUpperCase() + text.slice(1);
}
