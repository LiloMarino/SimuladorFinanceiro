import { displayIsoDate, displayMoney, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import type { SimulationEvents } from "@/types";
import type { ToastText } from "@/shared/lib/corporate-actions-toast";

type MarginCall = SimulationEvents["margin_call"];

/** O que fecha a operação no corte: a recompra da venda a descoberto ou a venda da compra com margem. */
const CUT_VERB = { short: "recomprou", margin: "vendeu" } as const;

/** O lado do preço em que a chamada de margem dispara: a alta fere quem vendeu, a queda fere quem comprou. */
const CALL_DIRECTION = { short: "acima de", margin: "abaixo de" } as const;

/** Como a operação que continua depois do corte se chama. */
const REMAINING_KIND = { short: "vendidas a descoberto", margin: "compradas com margem" } as const;

/** O preço que dispara a chamada, dito em frase; vazio quando não há preço. */
function callPriceSentence(ticker: string, side: MarginCall["calls"][number]["side"], callPrice: string | null) {
  if (callPrice === null) return "";
  return ` A chamada dispara se ${ticker} fechar ${CALL_DIRECTION[side]} ${displayMoney(callPrice)}.`;
}

/** Um aviso por operação chamada: a parte do jogador, o preço que a chamou, o que falta e até quando. */
export function callToast(call: MarginCall["calls"][number]): ToastText {
  const kind = call.side === "short" ? "venda a descoberto" : "compra com margem";
  return {
    title: `Chamada de margem em ${call.ticker}`,
    description: `Sua parte na ${kind} fechou em ${displayPercent(call.share, 0)}.${callPriceSentence(call.ticker, call.side, call.call_price)} Reponha ${displayMoney(call.restore)} até ${displayIsoDate(call.deadline)}; sem isso, o sistema fecha parte da operação.`,
  };
}

/** Um aviso por corte: a quantidade que fechou, o que puxou do caixa e da renda fixa e, havendo resto, quanto continua e a nova chamada. */
export function cutToast(cut: MarginCall["cuts"][number]): ToastText {
  const pulled = Number(cut.pulled) > 0 ? ` Antes, puxou ${displayMoney(cut.pulled)} do caixa e da renda fixa.` : "";
  const remaining =
    Number(cut.remaining) > 0
      ? ` Continuam ${displayQuantity(cut.remaining)} ações ${REMAINING_KIND[cut.side]}.${callPriceSentence(cut.ticker, cut.side, cut.call_price)}`
      : "";
  return {
    title: `Corte forçado em ${cut.ticker}`,
    description: `O sistema ${CUT_VERB[cut.side]} ${displayQuantity(cut.quantity)} a ${displayMoney(cut.price)}.${pulled}${remaining}`,
  };
}
