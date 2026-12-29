import { isDowngrade } from "@/shared/lib/credit";
import { displayMoney, displayPercent, displayRateIndex } from "@/shared/lib/utils/display";
import type { DebentureHolding, DebentureOffer, FixedIncomeOffer } from "@/types";

/** A taxa como o mercado escreve a debênture: o índice mais o adicional da nota ("CDI + 1,5%", "IPCA + 6,8%"). */
export function debentureRateLabel(rateIndex: DebentureOffer["rate_index"], spread: string | number) {
  return `${displayRateIndex(rateIndex)} + ${displayPercent(spread, 2, { trim: true })}`;
}

/** A diferença entre o preço do dia e a curva: negativa quando a nota caiu desde a compra. */
export function markOf(holding: Pick<DebentureHolding, "market_value" | "curve_value">) {
  return Number(holding.market_value) - Number(holding.curve_value);
}

/** O que a nota fez desde a compra, para a frase da venda. */
export function gradeChangeSentence(holding: Pick<DebentureHolding, "grade_at_purchase" | "grade">) {
  const { grade_at_purchase: before, grade: now } = holding;
  if (before === now)
    return `A nota é a mesma da sua compra (${now}): o preço do dia está na curva, e vender hoje não tem perda pela nota.`;
  if (isDowngrade(before, now))
    return `A nota caiu de ${before} para ${now} desde a sua compra: quem compra hoje quer o juro maior da nota nova, então paga menos que a curva.`;
  return `A nota subiu de ${before} para ${now} desde a sua compra: quem compra hoje aceita um juro menor, então paga mais que a curva.`;
}

/** O que esperar o acordo paga, em reais: a faixa do acordo ou, sem ela, o que a liquidação render. */
export function recoveryLabel(min: string | null, max: string | null) {
  if (min === null || max === null) return "o que a liquidação da empresa render";
  return `entre ${displayMoney(min)} e ${displayMoney(max)}`;
}

/** O motivo de o valor não servir, ou nulo quando dá para investir. */
export function buyBlockedReason(
  amount: number,
  offer: Pick<FixedIncomeOffer, "min_amount" | "available">,
  cash: number | undefined,
) {
  if (amount <= 0) return "Digite quanto quer investir.";
  if (offer.min_amount !== null && amount < Number(offer.min_amount))
    return `O mínimo desta emissão é ${displayMoney(offer.min_amount)}.`;
  if (offer.available !== null && amount > Number(offer.available))
    return `Restam ${displayMoney(offer.available)} desta emissão.`;
  if (cash !== undefined && amount > cash) return `Você tem ${displayMoney(cash)} em caixa.`;
  return null;
}

/** O que a nota de hoje diz sobre um calote; a empresa de jogador não tem código na bolsa. */
export function defaultRiskSentence(offer: Pick<FixedIncomeOffer, "credit_grade" | "ticker">) {
  if (offer.ticker === null)
    return "É a empresa de um jogador da sala: se ela quebrar, a dívida é paga com o que a liquidação dela render.";
  if (offer.credit_grade === "CCC")
    return "Nota CCC, a pior: a cada mês, de cada 100 empresas nela, 2 dão calote numa economia normal e até 5 numa recessão.";
  return `Nota ${offer.credit_grade}: nenhuma empresa dá calote com ela. O risco aparece se a nota, refeita a cada mês, cair até CCC.`;
}
