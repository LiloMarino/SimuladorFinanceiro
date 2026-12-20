import {
  bySelector,
  buttonNamed,
  byId,
  lastButtonStartingWith,
  summaryWithLabel,
  tableHeader,
  tableRow,
} from "../stage/targets";
import type { Target } from "../stage/stage-kit";

// Trechos da linha do tempo (índices de `beats` da entrada `buy-stock` em topics.ts)
export const LIST = 0;
export const ROW = 1;
export const DETAIL = 2;
export const TICKET = 3;
/** Clique no campo de quantidade e digitação da quantidade. */
export const SIZE = 4;
/** Preço e total da boleta. */
export const SUMMARY = 5;
export const CONFIRM = 6;
export const BOUGHT = 7;
export const PORTFOLIO = 8;

export const SIZE_FINDER = byId("order-size");
export const SIZE_TEXT = "100";

/** O que o cursor e o holofote apontam em cada trecho. */
export const TARGETS: Record<number, Target> = {
  [LIST]: { id: "list", finder: tableHeader("Ativo"), at: [0.3, 0.5], spotlight: false },
  [ROW]: { id: "row", finder: tableRow("PETR4"), at: [0.2, 0.5] },
  [DETAIL]: { id: "row", finder: tableRow("PETR4"), at: [0.2, 0.5], click: true },
  [TICKET]: { id: "buy", finder: buttonNamed("Comprar"), click: true, spotlight: false },
  [SIZE]: { id: "size", finder: SIZE_FINDER, at: [0.3, 0.5], click: true },
  [SUMMARY]: { id: "summary", finder: summaryWithLabel("Total estimado"), at: [0.8, 0.5] },
  [CONFIRM]: { id: "submit", finder: lastButtonStartingWith("Comprar "), click: true },
  [BOUGHT]: { id: "submit", finder: lastButtonStartingWith("Comprar "), spotlight: false },
  [PORTFOLIO]: { id: "position", finder: bySelector("[data-slot=card]"), cursor: false },
};
