import type { OrderPreview, OrderPreviewRequest } from "@/types";

/** Dados do exemplo: a conta do palco parte de R$ 100.000 em caixa e PETR4 a R$ 38,12. */
const STAGE_CASH_CENTS = 100_000_00;
const STAGE_PRICE_CENTS = 38_12;

const money = (cents: number) => (cents / 100).toFixed(2);

/** Prévia da compra de exemplo, calculada em centavos para fechar sem erro de ponto flutuante. */
export function fakeOrderPreview(request: OrderPreviewRequest): OrderPreview {
  const limitCents = request.limit_price != null ? Math.round(request.limit_price * 100) : null;
  const priceCents = limitCents ?? STAGE_PRICE_CENTS;
  const maxQuantity = Math.floor(STAGE_CASH_CENTS / priceCents);
  const quantity = request.max_size ? maxQuantity : Math.max(0, Math.floor(Number(request.quantity ?? 0)) || 0);
  const totalCents = quantity * priceCents;

  return {
    price: money(priceCents),
    quantity: String(quantity),
    total: money(totalCents),
    cash_before: money(STAGE_CASH_CENTS),
    cash_after: money(STAGE_CASH_CENTS - totalCents),
    max_quantity: String(maxQuantity),
    max_short_quantity: null,
    held: "0",
    reserved: "0",
    lent: "0",
    held_after: String(quantity),
    // Sem posição antes: o que a compra ocupa dos ativos, que partem só do caixa
    networth_share_after: String(totalCents / STAGE_CASH_CENTS),
    profit: null,
    tax: null,
    month_sales_after: null,
    exemption_limit: "20000.00",
    tax_due_date: null,
    sovereign: null,
    leverage: null,
  };
}
