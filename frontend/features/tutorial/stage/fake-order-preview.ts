import type { OrderPreview, OrderPreviewRequest } from "@/types";
import { moneyOf, stageLeveragePlan } from "./stage-leverage";

/** Dados do exemplo: a conta do palco parte de R$ 100.000 em caixa e PETR4 a R$ 38,12. */
export const STAGE_CASH_CENTS = 100_000_00;
export const STAGE_PRICE_CENTS = 38_12;

/** Com margem ou a descoberto, o jogador entrega metade do valor: o caixa sustenta o dobro de ações. */
const LEVERAGED_OWN_SHARE = 0.5;

/** Prévia da ordem de exemplo, calculada em centavos para fechar sem erro de ponto flutuante. */
export function fakeOrderPreview(request: OrderPreviewRequest): OrderPreview {
  const limitCents = request.limit_price != null ? Math.round(request.limit_price * 100) : null;
  const priceCents = limitCents ?? STAGE_PRICE_CENTS;
  const buying = request.action === "buy";
  const leveraged = request.leveraged === true;
  const cashLimit = leveraged ? Math.floor(STAGE_CASH_CENTS / LEVERAGED_OWN_SHARE) : STAGE_CASH_CENTS;
  const maxAffordable = Math.floor(cashLimit / priceCents);
  // Sem ações em carteira, a venda comum não tem o que vender; a venda a descoberto tem o teto da garantia
  const maxQuantity = buying ? maxAffordable : 0;
  const maxShortQuantity = Math.floor(STAGE_CASH_CENTS / LEVERAGED_OWN_SHARE / priceCents);
  const asked = Math.max(0, Math.floor(Number(request.quantity ?? 0)) || 0);
  const quantity = request.max_size ? (buying ? maxQuantity : maxShortQuantity) : asked;
  const totalCents = quantity * priceCents;

  const plan =
    leveraged && quantity > 0
      ? stageLeveragePlan({
          side: buying ? "margin" : "short",
          quantity,
          priceCents,
          cashCents: STAGE_CASH_CENTS,
        })
      : null;
  // A parte alavancada tira do caixa só a parte do jogador; o resto é empréstimo ou venda emprestada
  const cashAfterCents = plan
    ? STAGE_CASH_CENTS - plan.ownCashCents
    : buying
      ? STAGE_CASH_CENTS - totalCents
      : STAGE_CASH_CENTS;
  const heldAfter = buying ? quantity : leveraged ? -quantity : 0;
  // Sem posição antes, o patrimônio depois é o caixa que sobra mais o valor das ações (negativo na venda a descoberto)
  const assetsAfterCents = cashAfterCents + heldAfter * priceCents;

  return {
    price: moneyOf(priceCents),
    quantity: String(quantity),
    total: moneyOf(totalCents),
    cash_before: moneyOf(STAGE_CASH_CENTS),
    cash_after: moneyOf(cashAfterCents),
    max_quantity: String(maxQuantity),
    max_short_quantity: String(maxShortQuantity),
    held: "0",
    reserved: "0",
    lent: "0",
    held_after: String(heldAfter),
    networth_share_after: String((heldAfter * priceCents) / assetsAfterCents),
    profit: null,
    tax: null,
    tax_parts: [],
    tax_free_cause: null,
    month_sales_before: null,
    month_sales_after: null,
    exemption_limit: "20000.00",
    tax_due_date: null,
    sovereign: null,
    leverage: plan?.preview ?? null,
    fund_leverage: null,
  };
}
