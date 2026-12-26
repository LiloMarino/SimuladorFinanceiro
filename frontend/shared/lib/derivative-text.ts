/** Os textos das opções e dos contratos futuros que a ação, a página de futuros, a carteira e os avisos repetem. */

import { displayMoney, displayNumber, displayQuantity, displaySignedMoney } from "@/shared/lib/utils/display";
import type { ClosedDerivative, DerivativePositions, FutureContract, OptionKind } from "@/types";

type OptionPosition = DerivativePositions["options"][number];

export const OPTION_KIND_LABELS: Record<OptionKind, string> = { CALL: "Call", PUT: "Put" };

export const FUTURE_CONTRACT_TEXT: Record<
  FutureContract,
  { short: string; name: string; detail: string; one: string; many: string; button: string }
> = {
  INDEX: {
    short: "Bolsa",
    name: "Mini da bolsa",
    detail: "mini do Ibovespa",
    one: "mini da bolsa",
    many: "minis da bolsa",
    button: "da bolsa",
  },
  DOLLAR: {
    short: "Dólar",
    name: "Mini de dólar",
    detail: "mini de US$ 10 mil",
    one: "mini de dólar",
    many: "minis de dólar",
    button: "de dólar",
  },
};

// O preço do contrato de dólar vem em reais por US$ 1.000; o jogador o lê por US$ 1
const DOLLAR_QUOTE = 1000;

/** O preço de um contrato sem a unidade por extenso: "119.640" na bolsa, "R$ 5,3340" no dólar. */
export function futurePriceNumber(contract: FutureContract, price: string) {
  if (contract === "INDEX") return displayNumber(price, 0);
  return `R$\u00a0${displayNumber(Number(price) / DOLLAR_QUOTE, 4)}`;
}

/** O preço de um contrato como se lê sozinho: "119.640 pontos" ou "R$ 5,3340". */
export function futurePriceText(contract: FutureContract, price: string) {
  const number = futurePriceNumber(contract, price);
  return contract === "INDEX" ? `${number} pontos` : number;
}

/** "Put de R$ 28,50". */
export function optionName(kind: OptionKind, strike: string) {
  return `${OPTION_KIND_LABELS[kind]} de ${displayMoney(strike)}`;
}

/** O lado da posição em opção: "comprada · protege 400 PETR4", "vendida · coberta", "vendida · descoberta". */
export function optionSide(
  position: Pick<OptionPosition, "kind" | "ticker" | "quantity" | "covered" | "naked" | "protected_shares">,
) {
  if (Number(position.quantity) > 0) {
    return Number(position.protected_shares) > 0
      ? `comprada · protege ${displayQuantity(position.protected_shares)} ${position.ticker}`
      : "comprada";
  }
  if (Number(position.naked) === 0) return "vendida · coberta";
  if (position.kind === "PUT") return "vendida · com garantia";
  return Number(position.covered) > 0 ? "vendida · parte descoberta" : "vendida · descoberta";
}

/** O que acontece com o jogador no vencimento, em uma frase. */
export function optionSentence(position: Pick<OptionPosition, "kind" | "ticker" | "strike" | "quantity" | "naked">) {
  const { kind, ticker, strike } = position;
  const price = displayMoney(strike);
  if (Number(position.quantity) > 0) {
    return kind === "PUT"
      ? `Se ${ticker} cair abaixo de ${price}, você recebe a diferença.`
      : `Se ${ticker} subir além de ${price}, você recebe a diferença.`;
  }
  if (kind === "PUT") return `Se ${ticker} cair abaixo de ${price}, você paga a diferença.`;
  if (Number(position.naked) > 0) return `Se ${ticker} passar de ${price}, você paga a diferença.`;
  return `Acima de ${price}, a alta fica com quem comprou.`;
}

/** De que lado do empate a posição ganha (comprada) ou perde (vendida), no vencimento. */
export function optionBreakEvenSentence(
  position: Pick<OptionPosition, "kind" | "quantity" | "covered" | "protected_shares" | "break_even">,
) {
  if (position.break_even === null) return null;
  const side = position.kind === "CALL" ? "acima" : "abaixo";
  const price = displayMoney(position.break_even);
  const bought = Number(position.quantity) > 0;
  const sentence = `${bought ? "só dá lucro" : "dá prejuízo"} ${side} de ${price}.`;
  // A conta é só da opção: as ações que ela protege ou que a cobrem ficam de fora
  return Number(bought ? position.protected_shares : position.covered) > 0
    ? `Sem contar as ações, ${sentence}`
    : sentence.charAt(0).toUpperCase() + sentence.slice(1);
}

/** "1 mini da bolsa comprado", "2 minis de dólar vendidos". */
export function futureHolding(contract: FutureContract, quantity: string) {
  const size = Math.abs(Number(quantity));
  const text = FUTURE_CONTRACT_TEXT[contract];
  const side = Number(quantity) > 0 ? "comprado" : "vendido";
  return `${size} ${size === 1 ? text.one : text.many} ${side}${size === 1 ? "" : "s"}`;
}

/** "ganha R$ 239,00 a cada 1% de alta": o que a posição paga por movimento do preço. */
export function futureMovement(perPercent: string, quantity: string) {
  const direction = Number(quantity) > 0 ? "alta" : "queda";
  return `ganha ${displayMoney(Math.abs(Number(perPercent)))} a cada 1% de ${direction}`;
}

/** O nome de um encerramento: "PETR4 · Put de R$ 28,50" ou "Mini da bolsa"; o código vai ao lado. */
export function closedTitle(closed: Pick<ClosedDerivative, "ticker" | "kind" | "strike" | "contract">) {
  if (closed.contract !== null) return FUTURE_CONTRACT_TEXT[closed.contract].name;
  return `${closed.ticker} · ${optionName(closed.kind!, closed.strike!)}`;
}

/** A conta de um encerramento em uma ou duas frases: o preço, o que entrou ou saiu e o que a posição custou. */
export function closedSentence(closed: ClosedDerivative) {
  const forced = closed.reason === "OPTION_FORCED_CLOSE" || closed.reason === "FUTURE_FORCED_CLOSE";
  const forcedLead = closed.margin_cut
    ? "O jogo fechou a posição porque o caixa não cobria a garantia"
    : "O jogo fechou a posição";

  if (closed.contract !== null) {
    const holding = futureHolding(closed.contract, closed.bought ? closed.quantity : `-${closed.quantity}`);
    const lead = closed.expired ? "Venceu" : forced ? forcedLead : "Fechado antes do vencimento";
    const result = Number(closed.result);
    const outcome = result < 0 ? "você perdeu" : "você ganhou";
    return `${lead}: ${holding}. Somando os acertos de cada dia, ${outcome} ${displayMoney(Math.abs(result))}.`;
  }

  const amount = Number(closed.amount);
  const moved = `${displayMoney(Math.abs(amount))} ${amount < 0 ? "pagos" : "recebidos"}`;
  const entry = Number(closed.entry_amount);
  const opening = `${entry < 0 ? "Custou" : "Você tinha recebido"} ${displayMoney(Math.abs(entry))}.`;
  const quantity = `${displayQuantity(closed.quantity)} opções`;

  if (closed.expired) {
    const lead = `${closed.ticker} fechou a ${displayMoney(closed.price)}`;
    const difference = Number(closed.difference);
    if (difference > 0) return `${lead}: ${displayMoney(difference)} × ${quantity} = ${moved}. ${opening}`;
    const gap = Number(closed.price) - Number(closed.strike);
    const position = gap === 0 ? "no preço" : gap < 0 ? "abaixo do" : "acima do";
    return `${lead}, ${position} combinado: venceu sem valor. ${opening}`;
  }

  const verb = closed.bought ? "vendida" : "recomprada";
  const lead = forced ? `${forcedLead}: ${verb}` : verb.charAt(0).toUpperCase() + verb.slice(1);
  const when = forced ? "" : " antes do vencimento";
  return `${lead} a ${displayMoney(closed.price)}${when}: ${quantity} = ${moved}. ${opening}`;
}

/** O aviso de uma posição que o jogo encerrou: vencimento ou fechamento forçado. */
export function closedToast(closed: ClosedDerivative, fund: string | null) {
  const owner = fund === null ? "" : `Na ${fund}: `;
  const subject =
    closed.contract !== null
      ? `${fund === null ? "o seu" : "o"} ${FUTURE_CONTRACT_TEXT[closed.contract].one} (${closed.code})`
      : `${fund === null ? "a sua" : "a"} ${OPTION_KIND_LABELS[closed.kind!].toLowerCase()} de ${displayMoney(closed.strike!)} de ${closed.ticker} (${closed.code})`;
  const sentence = subject.charAt(0).toUpperCase() + subject.slice(1);
  const title = closed.expired ? `${owner}${sentence} venceu` : `${owner}O jogo fechou ${subject}`;
  const result = `Resultado: ${displaySignedMoney(closed.result)}.`;
  return { title, description: `${closedSentence(closed)} ${result}` };
}
