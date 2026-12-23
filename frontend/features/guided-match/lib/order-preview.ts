import type { OrderPreview, OrderPreviewRequest } from "@/types";

/** Quantas ações o pedido alcança: o máximo, o que o valor paga ou a quantidade digitada (zero com o campo vazio). */
function sizeOf(request: OrderPreviewRequest, price: number, maxQuantity: number) {
  if (request.max_size) return maxQuantity;
  if (request.amount) return Math.floor(Number(request.amount) / price);
  return Number(request.quantity ?? 0);
}

/**
 * A prévia da ordem que está sendo digitada, calculada sobre a gravada: preço, caixa e posição são os do
 * pregão em cena, e o tamanho é o do pedido.
 */
export function previewOf(recorded: OrderPreview, request: OrderPreviewRequest): OrderPreview {
  const selling = request.action === "sell";
  const cash = Number(recorded.cash_before);
  const held = Number(recorded.held);
  const price = Number(request.limit_price ?? recorded.price);
  const maxQuantity = selling ? held : Math.floor(cash / price);
  const size = sizeOf(request, price, maxQuantity);
  const total = size * price;
  const heldAfter = selling ? held - size : held + size;
  const shareByUnit = Number(recorded.networth_share_after) / Number(recorded.held_after);

  return {
    ...recorded,
    price: price.toFixed(2),
    quantity: String(size),
    total: total.toFixed(2),
    cash_after: (selling ? cash + total : cash - total).toFixed(2),
    max_quantity: String(maxQuantity),
    held_after: String(heldAfter),
    networth_share_after: String(shareByUnit * heldAfter),
  };
}
