import {
  AMOUNT,
  CASHOUT,
  DONE_CASH,
  DONE_TAX,
  DONE_VALUE,
  EARLY_CLOCK,
  EARLY_CLOCK_DAYS,
  EARLY_FIELD,
  EARLY_TAXES,
  INVEST,
  LATE_CLOCK,
  LATE_CLOCK_MONTHS,
  LATE_FIELD,
  LATE_TAXES,
  LIST,
  OPEN,
} from "../lib/apply-timeline";
import { displayMoney } from "@/shared/lib/utils/display";
import { fakeRedemptionQuote } from "../stage/fake-fixed-income";
import { STAGE_FI_PERMANENT_OFFER } from "../stage/stage-data";
import { byId, bySelector, lastButtonStartingWith, summaryWithLabel, tableRow } from "../stage/targets";
import type { Finder } from "../stage/targets";
import type { Target } from "../stage/stage-kit";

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

const LATE_QUOTE = fakeRedemptionQuote("late", Number(fakeRedemptionQuote("late", 0).max_amount));

/** A fala de cada peça da conta do resgate, na ordem em que ela se faz. */
export const CAPTIONS: Record<number, string> = {
  [DONE_VALUE]: `O título valia ${displayMoney(LATE_QUOTE.gross_amount ?? 0)}`,
  [DONE_TAX]: `O IR leva ${displayMoney(LATE_QUOTE.income_tax ?? 0)} do rendimento`,
  [DONE_CASH]: `Caíram ${displayMoney(LATE_QUOTE.net_amount ?? 0)} no caixa`,
};

/** A primeira linha da confirmação: o que caiu no caixa. */
const CASH_IN: Finder = (root) =>
  Array.from(root.querySelectorAll<HTMLElement>("b")).find((bold) => bold.textContent.endsWith("no caixa")) ?? null;

/** Voltar no tempo abre uma visita nova: as boletas montam de novo e cada trecho sai igual, venha o jogador de onde vier. */
export type Trail = { beat: number; visit: number };
export const followBeat = (trail: Trail, beat: number): Trail =>
  trail.beat === beat ? trail : { beat, visit: beat < trail.beat ? trail.visit + 1 : trail.visit };

/** A linha do título do exemplo na lista de ofertas. */
const OFFER_ROW: Finder = tableRow(STAGE_FI_PERMANENT_OFFER.name);
const INVEST_BUTTON = bySelector('[data-guided-target="invest-submit"]');
const TAXES = summaryWithLabel("Sai do título");

/** O relógio do título, sobre a boleta: o calendário e as réguas do imposto se explicam sozinhos, sem cursor. */
const CLOCK = bySelector('[data-slot="clock"]');
const CLOCK_TARGET: Target = { id: "clock", finder: CLOCK, cursor: false, spotlight: false };

/** O que o cursor e o holofote apontam em cada trecho; na conta do fim, só o holofote. */
export const TARGETS: Record<number, Target> = {
  ...Object.fromEntries(
    [
      ...Array.from({ length: EARLY_CLOCK_DAYS + 1 }, (_, day) => EARLY_CLOCK + day),
      ...Array.from({ length: LATE_CLOCK_MONTHS + 1 }, (_, month) => LATE_CLOCK + month),
    ].map((beat) => [beat, CLOCK_TARGET]),
  ),
  [LIST]: { id: "row", finder: OFFER_ROW, at: [0.35, 0.5] },
  [OPEN]: { id: "open", finder: OFFER_ROW, at: [0.2, 0.5], click: true },
  [AMOUNT]: { id: "amount", finder: INVEST_FIELD, at: [0.3, 0.5], click: true },
  [INVEST]: { id: "invest", finder: INVEST_BUTTON, click: true },
  [EARLY_FIELD]: { id: "early-field", finder: REDEEM_FIELD, at: [0.3, 0.5], click: true },
  [EARLY_TAXES]: { id: "early-taxes", finder: TAXES, at: [0.5, 0.3] },
  [LATE_FIELD]: { id: "late-field", finder: REDEEM_FIELD, at: [0.3, 0.5], click: true },
  [LATE_TAXES]: { id: "late-taxes", finder: TAXES, at: [0.5, 0.3] },
  [CASHOUT]: { id: "cashout", finder: CASHOUT_FINDER, click: true },
  [DONE_VALUE]: { id: "done-value", finder: bySelector('[data-slot="clock-value"]'), cursor: false },
  [DONE_TAX]: { id: "done-tax", finder: bySelector('[data-slot="clock-income-tax"]'), cursor: false },
  [DONE_CASH]: { id: "done-cash", finder: CASH_IN, cursor: false },
};
