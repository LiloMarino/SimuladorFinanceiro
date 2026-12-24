import type { FundDetails, FundSummary } from "@/types";

/** Em que ponto da vida a gestora está: fechada (antes da oferta), com a oferta aberta ou já negociada. */
export type FundStage = "closed" | "offer" | "listed";

export function fundStage(fund: Pick<FundSummary, "listed_on" | "offer_remaining">): FundStage {
  if (fund.listed_on === null) return "closed";
  return fund.offer_remaining === null ? "listed" : "offer";
}

/** O que a gestora deve, cada dívida com o nome que a tela usa no meio da frase. */
export const debtsOf = (
  fees: Pick<FundDetails["fees"], "loan_debt" | "payable" | "margin_loan" | "short_obligation">,
) => [
  { name: "empréstimo", value: Number(fees.loan_debt) },
  { name: "taxa a pagar", value: Number(fees.payable) },
  { name: "empréstimo da margem", value: Number(fees.margin_loan) },
  { name: "ações vendidas a descoberto", value: Number(fees.short_obligation) },
];

/** O patrimônio: a soma do que a gestora tem em cada classe, a preço de hoje, menos o que ela deve. */
export const netWorthOf = (fund: Pick<FundDetails, "composition"> & { fees: Parameters<typeof debtsOf>[0] }) =>
  fund.composition.reduce((sum, item) => sum + Number(item.value), 0) -
  debtsOf(fund.fees).reduce((sum, debt) => sum + debt.value, 0);

/** A parte das cotas que o gestor tem (fração de 0 a 1). */
export const managerShareOf = (fund: Pick<FundDetails, "holders" | "manager_player_id">) =>
  Number(fund.holders.find((holder) => holder.player_id === fund.manager_player_id)?.share ?? 0);

/** As cotas do gestor, que dão o controle quando passam da metade. */
export const managerQuotasOf = (fund: Pick<FundDetails, "holders" | "manager_player_id">) =>
  Number(fund.holders.find((holder) => holder.player_id === fund.manager_player_id)?.quotas ?? 0);

/** A linha do histórico em que o mês fechou sem lucro realizado: nada a distribuir. */
export const isLosingMonth = (row: FundDetails["distributions"][number]) => Number(row.realized_profit) <= 0;
