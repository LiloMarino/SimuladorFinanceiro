import { displayMoney } from "@/shared/lib/utils/display";
import type { FixedIncomeOffer } from "@/types";

/** Quanto ainda cabe aplicar na oferta e o que limita: o teto por jogador ou o que resta da emissão do banco. */
export function purchaseRoom(
  { player_cap: cap, available }: Pick<FixedIncomeOffer, "player_cap" | "available">,
  applied: number,
) {
  const capRoom = cap === null ? Infinity : Math.max(Number(cap) - applied, 0);
  const left = available === null ? Infinity : Number(available);
  const limitedBy = left < capRoom ? ("issuance" as const) : cap === null ? null : ("cap" as const);
  return { room: Math.min(capRoom, left), limitedBy };
}

/** Por que o valor digitado passa do que resta da emissão. */
export const issuanceRefusal = (left: number) =>
  left > 0
    ? `Restam ${displayMoney(left)} nesta emissão do banco: aplique até esse valor.`
    : "Essa emissão do banco esgotou.";
