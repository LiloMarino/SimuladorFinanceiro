import { valueAt } from "../figure/signal-scale";

/** O dinheiro posto em cada trecho de uma leitura. */
export const READING_STAKE = 1_000;

/** O fechamento do pregão `day`, contado de 1. */
export interface Signal {
  day: number;
  price: number;
}

export interface Trade {
  buy: Signal;
  sell: Signal;
  change: number;
}

type Rule = (day: number) => boolean;

/** As operações de uma regra: compra e venda se alternam, cada uma no fechamento do primeiro pregão em que vale. */
export function signalTrades(closes: readonly number[], buys: Rule, sells: Rule): Trade[] {
  const trades: Trade[] = [];
  let buy: Signal | null = null;
  closes.forEach((price, index) => {
    const day = index + 1;
    if (buy === null) {
      if (buys(day)) buy = { day, price };
    } else if (sells(day)) {
      trades.push({ buy, sell: { day, price }, change: price / buy.price - 1 });
      buy = null;
    }
  });
  return trades;
}

/** Um trecho de operações seguidas: o dinheiro de uma passa inteiro para a seguinte. */
export function stretch(trades: readonly Trade[]) {
  const factor = trades.reduce((total, trade) => total * (1 + trade.change), 1);
  return { trades, change: factor - 1, money: READING_STAKE * factor };
}

/** O dinheiro no dia fracionado `day`: acompanha o preço com a compra aberta e fica parado depois da venda. */
export const moneyAt = (closes: readonly number[], trades: readonly Trade[], day: number) =>
  trades.reduce(
    (money, { buy, sell }) =>
      day <= buy.day ? money : (money * valueAt(closes, Math.min(day, sell.day))!) / buy.price,
    READING_STAKE,
  );

/** Verde acima do que entrou, vermelho abaixo e sem cor no empate. */
export const moneyTone = (money: number) =>
  Math.abs(money - READING_STAKE) < 0.5 ? "" : money > READING_STAKE ? "fill-success" : "fill-destructive";
