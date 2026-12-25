/** O que a boleta de opções diz da ordem conferida pelo servidor. */

import { displayDayMonth, displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { OptionPreview } from "@/types";
import type { OptionGoal } from "./option-goals";

/** O resultado no vencimento que a tela mostra: junto das ações quando a ordem as protege ou é coberta por elas. */
export function shownPayoff(goal: OptionGoal, preview: OptionPreview) {
  const shares = goal === "protect" || goal === "earn" ? preview.with_shares : null;
  return shares
    ? { payoff: shares.with_option, sharesOnly: shares.shares_only, shares: shares.shares }
    : { payoff: preview.payoff, sharesOnly: null, shares: null };
}

/** O que acontece com o jogador se a ordem sair, em uma frase. */
export function optionMeaning(goal: OptionGoal, preview: OptionPreview) {
  const { ticker, kind, strike, expiry, action } = preview.order;
  const { payoff, shares } = shownPayoff(goal, preview);
  if (payoff === null) return "Essa ordem fecha a posição que você tem.";

  const price = displayMoney(strike);
  const date = displayDayMonth(expiry);
  const side = kind === "CALL" ? "acima" : "abaixo";

  if (action === "buy") {
    if (kind === "PUT" && shares !== null) {
      return `Se ${ticker} cair, em ${date} você recebe a diferença até ${price} e limita o prejuízo das suas ${displayQuantity(shares)} ações.`;
    }
    const otherSide = kind === "CALL" ? "abaixo" : "acima";
    return `Em ${date}, você recebe o quanto ${ticker} estiver ${side} de ${price}. Se estiver ${otherSide}, perde só o que pagou.`;
  }
  if (kind === "CALL" && Number(preview.naked) === 0) {
    return `O dinheiro é seu agora. Em troca, o que ${ticker} subir além de ${price} até ${date} fica com quem comprou.`;
  }
  return `O dinheiro é seu agora. Em ${date}, você paga o quanto ${ticker} estiver ${side} de ${price}.`;
}

/** O selo da venda: coberta pelas ações, descoberta ou com garantia em dinheiro; a compra não leva selo. */
export function optionBadge(preview: OptionPreview) {
  if (preview.order.action === "buy" || preview.payoff === null) return null;
  if (Number(preview.naked) === 0) return { label: "coberta", variant: "success" as const };
  return { label: preview.order.kind === "CALL" ? "descoberta" : "com garantia", variant: "warning" as const };
}

/** A venda de call que deixa opções sem ações por trás: a perda não tem teto e pede confirmação. */
export const isNakedCallSale = (preview: OptionPreview) =>
  preview.order.action === "sell" &&
  preview.order.kind === "CALL" &&
  Number(preview.opening) > 0 &&
  Number(preview.naked) > 0;
