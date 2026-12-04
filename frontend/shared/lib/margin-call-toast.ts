import { displayIsoDate, displayMoney, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import type { SimulationEvents } from "@/types";
import type { ToastText } from "@/shared/lib/corporate-actions-toast";

type MarginCall = SimulationEvents["margin_call"];

/** O que fecha a operação no corte: a recompra da venda a descoberto ou a venda da compra com margem. */
const CUT_VERB = { short: "recomprou", margin: "vendeu" } as const;

/** Um aviso por operação chamada: a parte do jogador, o que falta e até quando. */
export function callToast(call: MarginCall["calls"][number]): ToastText {
  const kind = call.side === "short" ? "venda a descoberto" : "compra com margem";
  return {
    title: `Chamada de margem em ${call.ticker}`,
    description: `Sua parte na ${kind} fechou em ${displayPercent(call.share, 0)}. Reponha ${displayMoney(call.restore)} até ${displayIsoDate(call.deadline)}; sem isso, o sistema fecha parte da operação.`,
  };
}

/** Um aviso por corte: o que o sistema puxou do caixa e da renda fixa e a quantidade que fechou. */
export function cutToast(cut: MarginCall["cuts"][number]): ToastText {
  const pulled = Number(cut.pulled) > 0 ? ` Antes, puxou ${displayMoney(cut.pulled)} do caixa e da renda fixa.` : "";
  return {
    title: `Corte forçado em ${cut.ticker}`,
    description: `O sistema ${CUT_VERB[cut.side]} ${displayQuantity(cut.quantity)} a ${displayMoney(cut.price)}.${pulled}`,
  };
}
