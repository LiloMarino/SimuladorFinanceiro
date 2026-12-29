import { addDays } from "date-fns";
import { toIso } from "@/shared/lib/utils/date-field";
import { displayIsoDate, displayPercent, displayQuantity, parseLocalDate } from "@/shared/lib/utils/display";
import type { BankShares, CompanyShares } from "@/types";
import type { ShareWords, VentureWords } from "./words";

/** As ações de um banco ou de uma empresa, no que os dois têm em comum. */
export type VentureShares = BankShares | CompanyShares;

type PremiumInput = Pick<VentureShares, "roe" | "selic" | "premium" | "rules">;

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
export function holderRole(holder: VentureShares["holders"][number], ownerId: number): string {
  if (holder.kind === "maker") return "Formador de mercado";
  if (holder.player_id === ownerId) return "Dono";
  return holder.kind === "bot" ? "Bot" : "Acionista";
}

/** "Você tem 1.000 ações (100,0%)". */
export function holdingText(
  words: Pick<ShareWords, "of">,
  shares: Pick<VentureShares, "name" | "my_quotas" | "quotas">,
): string {
  const mine = Number(shares.my_quotas);
  if (mine === 0) return `Você ainda não tem ações ${words.of} ${shares.name}`;
  const total = Number(shares.quotas);
  return `Você tem ${displayQuantity(shares.my_quotas)} ações (${displayPercent(total > 0 ? mine / total : 0, 1)})`;
}

/** A operação de capital que já corre e segura outra; undefined sem nenhuma. */
export function capitalBusy(shares: VentureShares): string | undefined {
  if (shares.listed_on !== null && shares.offer_closed_on === null) return "A oferta pública está aberta";
  if (shares.issuance !== null && shares.issuance.closed_on === null) return "Já há uma emissão aberta";
  if (shares.buyback?.state === "open") return "Há uma recompra em aberto";
  return undefined;
}

/** O motivo de o dono não vender ações novas hoje, na abertura de capital ou na emissão; undefined quando pode. */
export function newSharesBlock(
  shares: VentureShares,
  words: Pick<ShareWords, "theEntity" | "alone">,
): string | undefined {
  if (shares.frozen_until) return `Você governa o país. ${frozenNotice(shares.frozen_until, words).detail}`;
  return capitalBusy(shares) ?? (shares.assembly.current.length > 0 ? "Há uma assembleia em votação" : undefined);
}

/** O motivo escrito de quem não pode convocar a troca de dono; nulo quando pode. */
export function conveneBlockReason(
  option: VentureShares["assembly"]["options"][number] | undefined,
  { convene_quotas, my_quotas }: Pick<VentureShares["assembly"], "convene_quotas" | "my_quotas">,
  { theEntity, ofEntity }: Pick<VentureWords, "theEntity" | "ofEntity">,
): string | null {
  if (option === undefined || option.block === null) return null;
  switch (option.block) {
    case "share":
      return `Convocar exige ${displayQuantity(convene_quotas)} ações (10% ${ofEntity}) e você tem ${displayQuantity(my_quotas)}.`;
    case "interval":
      return option.next_allowed_on === null
        ? "Há uma assembleia de troca de dono a cada 3 meses."
        : `Há uma assembleia de troca de dono a cada 3 meses: a próxima pode ser convocada em ${displayIsoDate(option.next_allowed_on)}.`;
    case "unlisted":
      return `A assembleia só existe depois que ${theEntity} abre o capital.`;
    default:
      return "A assembleia não abre agora.";
  }
}

/** O que o dono que governa lê: até quando o banco ou a empresa segue no automático e quando as decisões voltam. */
export function frozenNotice(frozenUntil: string, { theEntity, alone }: Pick<ShareWords, "theEntity" | "alone">) {
  const back = displayIsoDate(toIso(addDays(parseLocalDate(frozenUntil), 1)));
  return {
    title: `Você governa o país: ${theEntity} segue ${alone} com o último plano até ${displayIsoDate(frozenUntil)}.`,
    detail: `As decisões voltam em ${back}.`,
  };
}
