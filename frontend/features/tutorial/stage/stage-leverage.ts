import type { LeveragePreview } from "@/types";
import { CALL_FLOOR } from "../lib/concept-examples";

/** Parte do valor da ordem que o jogador entrega de seu: a metade, na compra com margem e na venda a descoberto. */
const OPENING_SHARE = 0.5;
/** Pregões de um ano e de um mês, como o motor conta o juro e o aluguel de um mês. */
const BUSINESS_DAYS = 252;
const MONTH_SESSIONS = 21;

/** A Selic de 2019, o ano da partida do exemplo, e o adicional da sala sobre ela: o juro anual da compra com margem. */
const STAGE_SELIC = 0.065;
const MARGIN_SPREAD = 0.04;
export const STAGE_MARGIN_RATE = STAGE_SELIC + MARGIN_SPREAD;
/** O aluguel anual cobrado sobre o valor vendido a descoberto. */
const STAGE_SHORT_RENTAL_RATE = 0.03;
/** Provento por ação nos últimos 12 meses, que a venda a descoberto repassa ao dono das ações. */
const STAGE_TRAILING_PER_SHARE = 3.2;

/** Centavos para o texto de dinheiro da API. */
export const moneyOf = (cents: number) => (cents / 100).toFixed(2);

/** Arredonda o meio para o par, como o motor arredonda centavos. */
function roundCents(value: number) {
  const floor = Math.floor(value);
  const rest = value - floor;
  if (Math.abs(rest - 0.5) < 1e-9) return floor % 2 === 0 ? floor : floor + 1;
  return Math.round(value);
}

type LeveragePlanInput = {
  side: "margin" | "short";
  quantity: number;
  priceCents: number;
  cashCents: number;
};

/** A operação alavancada que a ordem abre, calculada em centavos com as regras do motor. */
export function stageLeveragePlan({ side, quantity, priceCents, cashCents }: LeveragePlanInput) {
  const valueCents = quantity * priceCents;
  const ownCents = roundCents(valueCents * OPENING_SHARE);
  const ownCashCents = Math.min(ownCents, cashCents);
  const ownFiCents = ownCents - ownCashCents;
  const rate = side === "margin" ? STAGE_MARGIN_RATE : STAGE_SHORT_RENTAL_RATE;
  const loanCents = side === "margin" ? valueCents - ownCashCents : 0;
  const costBaseCents = side === "margin" ? loanCents : valueCents;
  const monthlyCostCents = roundCents(((costBaseCents * rate) / BUSINESS_DAYS) * MONTH_SESSIONS);
  // Na compra a chamada vem quando a parte do jogador cai a 30% do valor; na venda, quando a garantia de 150% chega a 130%
  const callPrice =
    side === "margin"
      ? (loanCents - ownFiCents) / 100 / (1 - CALL_FLOOR) / quantity
      : ((valueCents / 100) * ((1 + OPENING_SHARE) / (1 + CALL_FLOOR))) / quantity;

  const preview: LeveragePreview = {
    side,
    quantity: String(quantity),
    value: moneyOf(valueCents),
    own_cash: moneyOf(ownCashCents),
    own_fi: moneyOf(ownFiCents),
    loan: moneyOf(loanCents),
    monthly_cost: moneyOf(monthlyCostCents),
    call_price: String(callPrice),
    trailing_per_share: String(STAGE_TRAILING_PER_SHARE),
    refusal: null,
    note: null,
  };
  return { preview, valueCents, ownCashCents };
}
