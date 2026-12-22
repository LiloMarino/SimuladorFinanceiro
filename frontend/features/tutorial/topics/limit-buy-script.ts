import {
  bookRow,
  bySelector,
  buttonNamed,
  byId,
  lastBookRow,
  lastButtonStartingWith,
  summaryWithLabel,
} from "../stage/targets";
import type { Target } from "../stage/stage-kit";

// Trechos da linha do tempo (índices de `beats` da entrada `limit-buy` em topics.ts)
/** A boleta como abre: Comprar e A mercado. */
export const MARKET_DEFAULT = 0;
/** Clique em "Limitada". */
export const LIMIT_KIND = 1;
/** Clique no campo de preço limite e digitação do preço. */
export const LIMIT_PRICE = 2;
/** Clique no campo de quantidade e digitação da quantidade. */
export const SIZE = 3;
export const SUMMARY = 4;
export const CONFIRM = 5;
/** A ordem pendente no livro de ofertas. */
export const WAITING = 6;
export const FILLED = 7;

export const LIMIT_FINDER = byId("order-limit");
export const LIMIT_TEXT = "37,50";
export const SIZE_FINDER = byId("order-size");
export const SIZE_TEXT = "100";
/** O cartão "Suas ordens", com o botão Cancelar. */
const MY_ORDERS_FINDER = bySelector('section[aria-label="Suas ordens"]');
export const KIND_FINDER = buttonNamed("Limitada");

/** O que o cursor e o holofote apontam em cada trecho. */
export const TARGETS: Record<number, Target> = {
  [MARKET_DEFAULT]: { id: "market", finder: buttonNamed("A mercado"), at: [0.5, 0.5] },
  [LIMIT_KIND]: { id: "limit", finder: KIND_FINDER, click: true },
  [LIMIT_PRICE]: { id: "limit-input", finder: LIMIT_FINDER, at: [0.3, 0.5], click: true },
  [SIZE]: { id: "size", finder: SIZE_FINDER, at: [0.3, 0.5], click: true },
  [SUMMARY]: { id: "summary", finder: summaryWithLabel("Total estimado"), at: [0.8, 0.5] },
  [CONFIRM]: { id: "submit", finder: lastButtonStartingWith("Comprar "), click: true },
  // A ordem acende nos dois lugares do livro: o cartão "Suas ordens" e a linha dela entre as ofertas
  [WAITING]: { id: "mine", finder: MY_ORDERS_FINDER, also: lastBookRow("Lilo"), at: [0.3, 0.5] },
  [FILLED]: { id: "mine", finder: bookRow("Lilo"), at: [0.3, 0.5], spotlight: false },
};
