/** O que a boleta de opções diz da ordem conferida pelo servidor. */

import {
  displayDayMonth,
  displayMoney,
  displayMoneyWhole,
  displayPercent,
  displayQuantity,
  displaySignedPercent,
} from "@/shared/lib/utils/display";
import type { OptionPreview } from "@/types";
import type { OptionGoal } from "./option-goals";

/** O resultado no vencimento que a tela mostra: junto das ações quando a ordem as protege ou é coberta por elas. */
export function shownPayoff(goal: OptionGoal, preview: OptionPreview) {
  const shares = goal === "protect" || goal === "earn" ? preview.with_shares : null;
  return shares
    ? { payoff: shares.with_option, sharesOnly: shares.shares_only, shares: shares.shares }
    : { payoff: preview.payoff, sharesOnly: null, shares: null };
}

/** Reais sem os centavos quando eles são zero: "R$ 56", "R$ 7,56". */
export function shortMoney(value: string | number) {
  const amount = Number(value);
  return Number.isInteger(amount) ? displayMoneyWhole(amount) : displayMoney(amount);
}

/** O resultado do vencimento em uma ou duas frases, a partir dos finais que o servidor entrega. */
export function payoffReading(goal: OptionGoal, preview: OptionPreview) {
  const { payoff, sharesOnly, shares } = shownPayoff(goal, preview);
  if (payoff === null || payoff.break_even === null) return null;

  const { ticker, kind, strike, action } = preview.order;
  const lowest = payoff.outcomes[0]!;
  const highest = payoff.outcomes[payoff.outcomes.length - 1]!;
  const agreed = shortMoney(strike);
  const breakEven = shortMoney(payoff.break_even);
  const premium = shortMoney(Math.abs(Number(lowest.premium)));
  const maxLoss = payoff.max_loss === null ? null : Number(payoff.max_loss);

  if (action === "buy") {
    if (sharesOnly) {
      const insured = `${displayQuantity(shares)} ações seguradas`;
      const protection =
        maxLoss! > 0
          ? `Com o seguro, o máximo que você perde nas ${insured}, contando de hoje, é ${shortMoney(maxLoss!)}, por mais que ${ticker} caia.`
          : `Com o seguro, as ${insured} não dão prejuízo, por mais que ${ticker} caia.`;
      return `${protection} Elas só dão lucro acima de ${breakEven}, já descontado o seguro.`;
    }
    const [move, other] = kind === "CALL" ? ["passar de", "Abaixo de"] : ["cair abaixo de", "Acima de"];
    return `Só dá lucro se ${ticker} ${move} ${breakEven}. ${other} ${agreed} você perde os ${premium} que pagou, e nada além disso.`;
  }

  if (sharesOnly) {
    const best = Number(highest.result);
    const ceiling =
      best > 0
        ? ` Somando as ${displayQuantity(shares)} ações presas, o máximo que dá para ganhar é ${shortMoney(best)}, por mais que ${ticker} suba.`
        : "";
    return `Você fica com os ${premium}.${ceiling} Só dá prejuízo se ${ticker} cair abaixo de ${breakEven}.`;
  }
  if (kind === "CALL") {
    return `Dá prejuízo se ${ticker} passar de ${breakEven}. Até ${agreed} você fica com os ${premium} inteiros; mais para cima, a conta cresce sem limite.`;
  }
  return `Dá prejuízo se ${ticker} cair abaixo de ${breakEven}. De ${agreed} para cima você fica com os ${premium} inteiros; se ${ticker} for a zero, a perda chega a ${shortMoney(maxLoss!)}.`;
}

/** A linha do empate da boleta: de que lado dele a ordem ganha ou perde, e a conta que leva até ele. */
export function breakEvenReading(goal: OptionGoal, preview: OptionPreview) {
  const { payoff, sharesOnly } = shownPayoff(goal, preview);
  const found = payoff?.outcomes.find((outcome) => outcome.kind === "break_even");
  if (!found) return null;

  const { kind, strike, action } = preview.order;
  const buying = action === "buy";
  // Com as ações, a opção soma ao preço de hoje na proteção e desconta dele na venda coberta
  const above = sharesOnly ? buying : kind === "CALL";
  const base = sharesOnly ? `${shortMoney(preview.spot)} de hoje` : `${shortMoney(strike)} combinados`;
  return {
    label: `${buying ? "Só dá lucro" : "Dá prejuízo"} ${above ? "acima" : "abaixo"} de`,
    price: found.price,
    note: `${displaySignedPercent(found.change, 1)} sobre hoje: os ${base} ${above ? "mais" : "menos"} os ${shortMoney(preview.price)} que você ${buying ? "pagou" : "recebeu"}`,
  };
}

/** A chance que interessa ao objetivo: dar lucro, dar prejuízo ou a ação passar do preço combinado. */
export function chanceReading(goal: OptionGoal, preview: OptionPreview) {
  const { payoff, sharesOnly } = shownPayoff(goal, preview);
  if (payoff === null) return null;

  const { ticker, kind, strike, action } = preview.order;
  const read = (label: string, chance: number) => ({
    label,
    value: displayPercent(chance, 0),
    hint: `${displayPercent(chance, 0)} quer dizer ${Math.round(chance * 100)} de cada 100 vezes, pela oscilação dos últimos 3 meses.`,
  });
  if (goal === "protect" || sharesOnly) {
    const side = kind === "CALL" ? "acima" : "abaixo";
    return read(`Chance de ${ticker} terminar ${side} de ${shortMoney(strike)}`, Number(preview.exercise_chance));
  }
  return action === "buy"
    ? read("Chance de dar lucro", Number(preview.gain_chance))
    : read("Chance de dar prejuízo", 1 - Number(preview.gain_chance));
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
      return `Se ${ticker} terminar abaixo de ${price} em ${date}, você recebe a diferença, e isso segura a queda das suas ${displayQuantity(shares)} ações.`;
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
