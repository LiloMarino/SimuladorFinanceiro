import { fakeRedemptionQuote } from "../stage/fake-fixed-income";
import { STAGE_FI_RARE_OFFER } from "../stage/stage-data";
import { byId, bySelector, lastButtonStartingWith, summaryWithLabel, tableRow } from "../stage/targets";
import type { Finder } from "../stage/targets";
import type { Target } from "../stage/stage-kit";

// Trechos da linha do tempo (índices de `beats` da entrada `apply-fixed-income` em topics.ts)
/** A lista de ofertas, com a taxa e o prazo do título do exemplo em destaque. */
export const LIST = 0;
/** Clique em Investir na linha do título. */
export const OPEN = 1;
/** Clique no campo de valor e digitação dos R$ 5.000. */
export const AMOUNT = 2;
/** Clique em Investir na boleta. */
export const INVEST = 3;
/** Dez dias depois: o valor do resgate de tudo é digitado. */
export const EARLY_FIELD = 4;
/** Dez dias depois: o IOF e o IR do resgate. */
export const EARLY_TAXES = 5;
/** Um ano depois: o valor do resgate de tudo é digitado. */
export const LATE_FIELD = 6;
/** Um ano depois: o IOF zerado e o IR menor. */
export const LATE_TAXES = 7;
/** Clique em Resgatar tudo. */
export const CASHOUT = 8;
/** A confirmação, com o dinheiro no caixa. */
export const DONE = 9;

/** O campo de valor da aba Investir. */
export const INVEST_FIELD = byId("invest-amount");
/** O campo de valor da aba Resgatar. */
export const REDEEM_FIELD = byId("redeem-amount");
/** Os dígitos do valor aplicado: o campo formata em reais enquanto recebe os centavos. */
export const INVEST_TEXT = "500000";

/** Os dígitos do resgate de tudo em cada momento: o campo recebe o líquido que o título devolve. */
export const REDEEM_TEXT = {
  early: fakeRedemptionQuote("early", 0).max_amount.replace(".", ""),
  late: fakeRedemptionQuote("late", 0).max_amount.replace(".", ""),
};
export const CASHOUT_FINDER = lastButtonStartingWith("Resgatar tudo");

/** A linha do título do exemplo na lista de ofertas. */
const OFFER_ROW: Finder = tableRow(STAGE_FI_RARE_OFFER.name);
const INVEST_BUTTON = bySelector('[data-guided-target="invest-submit"]');
const TAXES = summaryWithLabel("Sai do título");

/** O que o cursor e o holofote apontam em cada trecho; a confirmação se explica sozinha, sem cursor. */
export const TARGETS: Record<number, Target> = {
  [LIST]: { id: "row", finder: OFFER_ROW, at: [0.35, 0.5] },
  [OPEN]: { id: "open", finder: OFFER_ROW, at: [0.2, 0.5], click: true },
  [AMOUNT]: { id: "amount", finder: INVEST_FIELD, at: [0.3, 0.5], click: true },
  [INVEST]: { id: "invest", finder: INVEST_BUTTON, click: true },
  [EARLY_FIELD]: { id: "early-field", finder: REDEEM_FIELD, at: [0.3, 0.5], click: true },
  [EARLY_TAXES]: { id: "early-taxes", finder: TAXES, at: [0.5, 0.3] },
  [LATE_FIELD]: { id: "late-field", finder: REDEEM_FIELD, at: [0.3, 0.5], click: true },
  [LATE_TAXES]: { id: "late-taxes", finder: TAXES, at: [0.5, 0.3] },
  [CASHOUT]: { id: "cashout", finder: CASHOUT_FINDER, click: true },
  [DONE]: { id: "done", finder: bySelector('[data-slot="card"] b'), cursor: false },
};
