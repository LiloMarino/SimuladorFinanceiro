import { displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";
import { rightsLeftOf } from "./fund-pending";

type Issuance = NonNullable<FundDetails["issuance"]>;

/** A parte do cotista na emissão: o direito dele sobre o total de cotas novas. */
export function preferenceShareOf(issuance: Pick<Issuance, "my_rights" | "quotas">): number {
  const quotas = Number(issuance.quotas);
  return quotas > 0 ? Number(issuance.my_rights ?? 0) / quotas : 0;
}

/** O que o direito restante garante: comprar as cotas que faltam mantém a parte do anúncio. */
export function preferenceShareNote(issuance: Pick<Issuance, "my_rights" | "my_bought" | "quotas">): string {
  const left = displayQuantity(String(rightsLeftOf(issuance)));
  return `Comprar as ${left} cotas que faltam do seu direito mantém a sua parte de ${displayPercent(preferenceShareOf(issuance), 1)}.`;
}
