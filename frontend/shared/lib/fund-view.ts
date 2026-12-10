import type { FundDetails, FundSummary } from "@/types";

/** Em que ponto da vida a gestora está: fechada (antes da oferta), com a oferta aberta ou já negociada. */
export type FundStage = "closed" | "offer" | "listed";

export function fundStage(fund: Pick<FundSummary, "listed_on" | "offer_remaining">): FundStage {
  if (fund.listed_on === null) return "closed";
  return fund.offer_remaining === null ? "listed" : "offer";
}

/** O patrimônio: a soma do que a gestora tem em cada classe, a preço de hoje, menos a taxa a pagar e a dívida dos empréstimos. */
export const netWorthOf = (
  fund: Pick<FundDetails, "composition"> & { fees: Pick<FundDetails["fees"], "payable" | "loan_debt"> },
) =>
  fund.composition.reduce((sum, item) => sum + Number(item.value), 0) -
  Number(fund.fees.payable) -
  Number(fund.fees.loan_debt);

/** A parte das cotas que o gestor tem (fração de 0 a 1). */
export const managerShareOf = (fund: Pick<FundDetails, "holders" | "manager_player_id">) =>
  Number(fund.holders.find((holder) => holder.player_id === fund.manager_player_id)?.share ?? 0);

/** As cotas do gestor, que dão o controle quando passam da metade. */
export const managerQuotasOf = (fund: Pick<FundDetails, "holders" | "manager_player_id">) =>
  Number(fund.holders.find((holder) => holder.player_id === fund.manager_player_id)?.quotas ?? 0);

/** A linha do histórico em que o mês fechou sem lucro realizado: nada a distribuir. */
export const isLosingMonth = (row: FundDetails["distributions"][number]) => Number(row.realized_profit) <= 0;
