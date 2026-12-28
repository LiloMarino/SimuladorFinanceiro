import { addDays } from "date-fns";
import { toIso } from "@/shared/lib/utils/date-field";
import { displayIsoDate, displayPercent, displayQuantity, parseLocalDate } from "@/shared/lib/utils/display";
import type { CompanyShares } from "@/types";

type PremiumInput = Pick<CompanyShares, "roe" | "selic" | "premium" | "rules">;

/** A conta do prêmio com os números de hoje, escrita por extenso. */
export function premiumMath({ roe, selic, premium, rules }: PremiumInput): string {
  if (roe === null) return `Com menos de ${rules.premium_min_months} meses fechados, o prêmio é zero.`;

  const spread = Number(roe) - Number(selic);
  const raw = spread * Number(rules.premium_factor);
  const percent = (value: number | string) => displayPercent(value);
  const capped = Math.abs(raw) > Number(rules.premium_limit);
  return `ROE de ${percent(roe)} menos SELIC de ${percent(selic)} dá ${percent(spread)}; vezes ${Number(rules.premium_factor)}, ${
    capped ? `limitado a ${percent(premium)}` : `prêmio de ${percent(premium)}`
  }.`;
}

/** Como o acionista aparece na lista: quem comanda, o formador de mercado, um bot ou um jogador. */
export function holderRole(holder: CompanyShares["holders"][number], ownerId: number): string {
  if (holder.kind === "maker") return "Formador de mercado";
  if (holder.player_id === ownerId) return "Dono";
  return holder.kind === "bot" ? "Bot" : "Acionista";
}

/** O motivo escrito de quem não pode convocar a troca de dono; nulo quando pode. */
export function conveneBlockReason(
  option: CompanyShares["assembly"]["options"][number] | undefined,
  { convene_quotas, my_quotas }: Pick<CompanyShares["assembly"], "convene_quotas" | "my_quotas">,
): string | null {
  if (option === undefined || option.block === null) return null;
  switch (option.block) {
    case "share":
      return `Convocar exige ${displayQuantity(convene_quotas)} ações (10% da empresa) e você tem ${displayQuantity(my_quotas)}.`;
    case "interval":
      return option.next_allowed_on === null
        ? "Há uma assembleia de troca de dono a cada 3 meses."
        : `Há uma assembleia de troca de dono a cada 3 meses: a próxima pode ser convocada em ${displayIsoDate(option.next_allowed_on)}.`;
    case "unlisted":
      return "A assembleia só existe depois que a empresa abre o capital.";
    default:
      return "A assembleia não abre agora.";
  }
}

/** O que o dono que governa lê: até quando a empresa segue sozinha e quando as decisões voltam. */
export function frozenNotice(frozenUntil: string) {
  const back = displayIsoDate(toIso(addDays(parseLocalDate(frozenUntil), 1)));
  return {
    title: `Você governa o país: a empresa segue sozinha com o último plano até ${displayIsoDate(frozenUntil)}.`,
    detail: `As decisões voltam em ${back}.`,
  };
}
