import { displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";

type Issuance = NonNullable<FundDetails["issuance"]>;

/** O que ainda resta do direito de preferência do jogador na emissão; 0 sem direito ou com tudo usado. */
export const rightsLeftOf = (issuance: Pick<Issuance, "my_rights" | "my_bought">) =>
  issuance.my_rights === null ? 0 : Math.max(Number(issuance.my_rights) - Number(issuance.my_bought ?? 0), 0);

/** O direito que o jogador ainda pode comprar agora: só a emissão aberta na fase de preferência o tem; fora dela, 0. */
export const preferenceLeftOf = (issuance: Pick<Issuance, "closed_on" | "phase" | "my_rights" | "my_bought"> | null) =>
  issuance !== null && issuance.closed_on === null && issuance.phase === "preference" ? rightsLeftOf(issuance) : 0;

/** A parte de quem tem a preferência: o direito dele sobre o total de partes novas. */
export function preferenceShareOf(issuance: Pick<Issuance, "my_rights" | "quotas">): number {
  const quotas = Number(issuance.quotas);
  return quotas > 0 ? Number(issuance.my_rights ?? 0) / quotas : 0;
}

/** O que o direito restante garante: comprar o que falta mantém a parte do anúncio. */
export function preferenceShareNote(
  issuance: Pick<Issuance, "my_rights" | "my_bought" | "quotas">,
  units: string,
): string {
  const left = displayQuantity(String(rightsLeftOf(issuance)));
  return `Comprar as ${left} ${units} que faltam do seu direito mantém a sua parte de ${displayPercent(preferenceShareOf(issuance), 1)}.`;
}
