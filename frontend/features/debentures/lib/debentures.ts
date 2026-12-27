import { isDowngrade } from "@/shared/lib/credit";
import { displayMoney, displayPercent, displayRateIndex } from "@/shared/lib/utils/display";
import type { DebentureHolding, DebentureIssuer, DebentureOffer, StockGrade } from "@/types";

/** A taxa como o mercado escreve a debênture: o índice mais o adicional da nota ("CDI + 1,5%", "IPCA + 6,8%"). */
export function debentureRateLabel(rateIndex: DebentureOffer["rate_index"], spread: string | number) {
  return `${displayRateIndex(rateIndex)} + ${displayPercent(spread, 2, { trim: true })}`;
}

/** Quem emitiu, com o código da ação quando é uma empresa da bolsa ("Vale · VALE3"). */
export function issuerLabel(issuer: DebentureIssuer) {
  return issuer.ticker ? `${issuer.name} · ${issuer.ticker}` : issuer.name;
}

export const KIND_LABELS: Record<DebentureOffer["kind"], string> = {
  COMMON: "Comum",
  INCENTIVIZED: "Incentivada",
};

/** Quanto do volume da emissão ainda está à venda, de 0 a 1. */
export function availableShare(offer: Pick<DebentureOffer, "available" | "volume">) {
  const volume = Number(offer.volume);
  return volume > 0 ? Math.min(1, Math.max(0, Number(offer.available) / volume)) : 0;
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

const wholePercent = (fraction: string | number) => `${Math.round(Number(fraction) * 100)}%`;

/**
 * A leitura da nota de uma ação em uma frase, com os dois números da conta:
 * "A ação oscila 30% ao ano e está 15% abaixo do pico de 12 meses: 30 + 15 = 45, nota A."
 */
export function gradeReading(stock: Pick<StockGrade, "grade" | "volatility" | "drawdown">) {
  const { grade, volatility, drawdown } = stock;
  if (grade === null || volatility === null || drawdown === null) return null;
  const points = Math.round(Number(volatility) * 100);
  const fall = Math.round(Number(drawdown) * 100);
  const where = fall === 0 ? "está no pico de 12 meses" : `está ${wholePercent(drawdown)} abaixo do pico de 12 meses`;
  return `A ação oscila ${wholePercent(volatility)} ao ano e ${where}: ${points} + ${fall} = ${points + fall}, nota ${grade}.`;
}

/** O que esperar o acordo paga, em reais: a faixa do acordo ou, sem ela, o que a liquidação render. */
export function recoveryLabel(min: string | null, max: string | null) {
  if (min === null || max === null) return "o que a liquidação da empresa render";
  return `entre ${displayMoney(min)} e ${displayMoney(max)}`;
}

/** O motivo de o valor não servir, ou nulo quando dá para investir. */
export function buyBlockedReason(
  amount: number,
  offer: Pick<DebentureOffer, "min_amount" | "available">,
  cash: number | undefined,
) {
  if (amount <= 0) return "Digite quanto quer investir.";
  if (amount < Number(offer.min_amount)) return `O mínimo desta emissão é ${displayMoney(offer.min_amount)}.`;
  if (amount > Number(offer.available)) return `Restam ${displayMoney(offer.available)} desta emissão.`;
  if (cash !== undefined && amount > cash) return `Você tem ${displayMoney(cash)} em caixa.`;
  return null;
}
