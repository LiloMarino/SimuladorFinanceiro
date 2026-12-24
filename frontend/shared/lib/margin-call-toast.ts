import { displayIsoDate, displayMoney, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import type { SimulationEvents } from "@/types";
import type { ToastText } from "@/shared/lib/corporate-actions-toast";

type MarginCall = SimulationEvents["margin_call"];

/** O que fecha a operação na chamada: a recompra da venda a descoberto ou a venda da compra com margem. */
const CUT_VERB = { short: "recomprou", margin: "vendeu" } as const;

/** O lado do preço em que a chamada de margem dispara: a alta fere quem vendeu, a queda fere quem comprou. */
const CALL_DIRECTION = { short: "acima de", margin: "abaixo de" } as const;

/** O preço que dispara a chamada, dito em frase; vazio quando não há preço. */
function callPriceSentence(ticker: string, side: MarginCall["calls"][number]["side"], callPrice: string | null) {
  if (callPrice === null) return "";
  return ` A chamada dispara se ${ticker} fechar ${CALL_DIRECTION[side]} ${displayMoney(callPrice)}.`;
}

/**
 * Um aviso por operação chamada: a parte de quem deve, o preço que a chamou e a abertura em que a operação fecha
 * inteira. `fund` é o nome da gestora dona da conta; nulo na conta pessoal.
 */
export function callToast(call: MarginCall["calls"][number], fund: string | null = null): ToastText {
  const owner = fund === null ? "Sua parte na" : `Na ${fund}, a parte da gestora na`;
  const kind = call.side === "short" ? "venda a descoberto" : "compra com margem";
  return {
    title: `Chamada de margem em ${call.ticker}`,
    description: `${owner} ${kind} fechou em ${displayPercent(call.share, 0)}.${callPriceSentence(call.ticker, call.side, call.call_price)} Se a parte não voltar acima de 30% até a abertura de ${displayIsoDate(call.deadline)}, o sistema fecha a operação inteira.`,
  };
}

/** Um aviso por operação fechada: a quantidade, o preço e quanto a operação rendeu ou custou. */
export function cutToast(cut: MarginCall["cuts"][number], fund: string | null = null): ToastText {
  const actor = fund === null ? "O sistema" : `Na ${fund}, o sistema`;
  const result = Number(cut.result);
  const outcome =
    result >= 0 ? `A operação rendeu ${displayMoney(result)}.` : `A operação custou ${displayMoney(-result)}.`;
  return {
    title: `Operação fechada em ${cut.ticker}`,
    description: `${actor} ${CUT_VERB[cut.side]} ${displayQuantity(cut.quantity)} a ${displayMoney(cut.price)} e fechou a operação inteira. ${outcome}`,
  };
}
