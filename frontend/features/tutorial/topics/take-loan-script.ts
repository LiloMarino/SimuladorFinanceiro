import { bySelector, buttonNamed, byId, innermostStartingWith, markLabel } from "../stage/targets";
import type { Target } from "../stage/stage-kit";

// Trechos da linha do tempo (índices de `beats` da entrada `take-loan` em topics.ts)
/** O selo da nota com o juro dela. */
export const OFFER = 0;
/** A linha do juro ao ano e ao mês. */
export const RATE = 1;
/** Clique no campo de valor e digitação do valor. */
export const AMOUNT = 2;
/** A parcela mensal e o juro no prazo todo, em 24 meses. */
export const COST = 3;
/** Clique na marca de 12 meses: a parcela sobe e o juro cai. */
export const SHORT_TERM = 4;
/** Clique de volta na marca de 24 meses. */
export const BACK_TERM = 5;
/** O aviso que compara o rendimento da carteira com o juro. */
export const ALERT = 6;
export const REVIEW_BUTTON = 7;
/** A revisão do empréstimo, com o total a pagar e a nota no fim do mês. */
export const REVIEW = 8;
export const SIGNED = 9;

export const AMOUNT_FINDER = byId("loan-amount");
/** Os dígitos do valor: o campo formata em reais enquanto recebe os centavos. */
export const AMOUNT_TEXT = "5000000";
export const LOAN_AMOUNT = 50_000;
export const TERM_FINDER = bySelector('input[type="range"]');
export const LONG_TERM = 24;
export const SHORTER_TERM = 12;
export const SHORT_MARK_FINDER = markLabel(String(SHORTER_TERM));
export const LONG_MARK_FINDER = markLabel(String(LONG_TERM));
const REVIEW_FINDER = buttonNamed("Revisar e assinar");

/** O que o cursor e o holofote apontam em cada trecho; a revisão se explica sozinha, sem cursor. */
export const TARGETS: Record<number, Target> = {
  [OFFER]: { id: "grade", finder: innermostStartingWith("Nota A"), at: [0.5, 0.5] },
  [RATE]: { id: "rate", finder: bySelector("[data-loan-rate]"), at: [0.4, 0.5] },
  [AMOUNT]: { id: "amount", finder: AMOUNT_FINDER, at: [0.3, 0.5], click: true },
  [COST]: { id: "cost", finder: bySelector("[data-loan-cost]"), at: [0.25, 0.5] },
  [SHORT_TERM]: { id: "short", finder: SHORT_MARK_FINDER, click: true },
  [BACK_TERM]: { id: "long", finder: LONG_MARK_FINDER, click: true },
  [ALERT]: { id: "alert", finder: bySelector('[data-slot="alert"]'), at: [0.3, 0.5] },
  [REVIEW_BUTTON]: { id: "review", finder: REVIEW_FINDER, click: true },
  [REVIEW]: { id: "dialog", finder: bySelector('[data-slot="dialog-content"]'), cursor: false, spotlight: false },
  [SIGNED]: { id: "signed", finder: REVIEW_FINDER, spotlight: false },
};
