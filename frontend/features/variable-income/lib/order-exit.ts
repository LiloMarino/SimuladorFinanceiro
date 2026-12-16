import { displayMoney, displaySignedPercent } from "@/shared/lib/utils/display";
import type { Order, OrderAction, Position } from "@/types";
import { isOpenOrder } from "./order-book";

/** Ações da posição fora de qualquer ordem aberta e de empréstimo: a quantidade que a saída em par pode proteger. */
export function freeSharesOf(position: Pick<Position, "size" | "reserved" | "lending"> | null | undefined): number {
  if (!position) return 0;
  const lent = position.lending ? Number(position.lending.lent) : 0;
  return Math.max(0, Number(position.size) - Number(position.reserved) - lent);
}

/** A quantidade vendida a descoberto que ainda não tem recompra aberta: o vendido menos o que as ordens de compra abertas do jogador já cobrem. */
export function uncoveredShortOf(position: Pick<Position, "size"> | null | undefined, ownOrders: Order[]): number {
  const short = position ? Math.max(0, -Number(position.size)) : 0;
  if (short === 0) return 0;
  // O par de recompra cobre uma vez só: as duas pernas protegem as mesmas ações
  const covered = myOrderEntriesOf(ownOrders.filter((order) => isOpenOrder(order) && order.action === "buy")).reduce(
    (sum, entry) => sum + Number(entry.kind === "pair" ? entry.target.remaining : entry.order.remaining),
    0,
  );
  return Math.max(0, short - covered);
}

/** O preço de chamada da operação alavancada da posição; nulo sem operação alavancada ou sem chamada possível. */
export function callPriceOf(position: Pick<Position, "leverage"> | null | undefined): number | null {
  const call = position?.leverage?.call_price;
  return call == null ? null : Number(call);
}

/** O que impede cada preço da saída em par: na venda o alvo fica acima de hoje e a proteção abaixo; na recompra, o inverso. */
export type ExitErrors = { target: string | null; protection: string | null };

type ExitPrices = {
  action: OrderAction;
  targetPrice: number | null;
  protectionPrice: number | null;
  todayPrice: number;
  /** O preço de chamada da operação alavancada: a proteção fica do lado de cá dele */
  callPrice: number | null;
};

export function exitErrorsOf({ action, targetPrice, protectionPrice, todayPrice, callPrice }: ExitPrices): ExitErrors {
  const selling = action === "sell";
  const today = displayMoney(todayPrice);
  const targetWrongSide = targetPrice !== null && (selling ? targetPrice <= todayPrice : targetPrice >= todayPrice);
  const protectionWrongSide =
    protectionPrice !== null && (selling ? protectionPrice >= todayPrice : protectionPrice <= todayPrice);
  // A chamada encerra a posição antes: do outro lado dela a proteção nunca dispara
  const beyondCall =
    protectionPrice !== null &&
    callPrice !== null &&
    (selling ? protectionPrice <= callPrice : protectionPrice >= callPrice);
  const callText = `A chamada de margem a ${displayMoney(callPrice ?? 0)} encerra a posição antes: a proteção fica ${
    selling ? "acima" : "abaixo"
  } dela.`;
  const targetText = selling
    ? `O alvo vende quando o preço sobe: ele fica acima de hoje (${today}).`
    : `O alvo recompra quando o preço cai: ele fica abaixo de hoje (${today}).`;
  const protectionText = selling
    ? `A proteção vende quando o preço cai: ela fica abaixo de hoje (${today}).`
    : `A proteção recompra quando o preço sobe: ela fica acima de hoje (${today}).`;
  return {
    target: targetWrongSide ? targetText : null,
    protection: protectionWrongSide ? protectionText : beyondCall ? callText : null,
  };
}

/** A distância do preço até o de hoje, como o campo a mostra ("+10,7% de hoje"); nulo sem preço digitado. */
export function distanceFromToday(price: number | null, todayPrice: number): string | null {
  if (price === null || todayPrice <= 0) return null;
  return `${displaySignedPercent(price / todayPrice - 1, 1)} de hoje`;
}

/** O resultado da saída em cada desfecho, sobre o preço médio da posição: na venda o lucro é vender acima dele; na recompra, recomprar abaixo. */
export type ExitScenario = { total: number; result: number };

export function exitScenariosOf(
  action: OrderAction,
  quantity: number,
  averagePrice: number,
  targetPrice: number,
  protectionPrice: number,
): { target: ExitScenario; protection: ExitScenario } {
  const direction = action === "sell" ? 1 : -1;
  const scenario = (price: number): ExitScenario => ({
    total: price * quantity,
    result: direction * (price - averagePrice) * quantity,
  });
  return { target: scenario(targetPrice), protection: scenario(protectionPrice) };
}

/** As duas pernas de uma saída em par aberta, ou a ordem avulsa. */
export type MyOrderEntry =
  | { kind: "single"; order: Order }
  | {
      kind: "pair";
      /** A perna limitada do alvo; guarda a reserva do par */
      target: Order;
      /** A perna stop que executa a mercado quando o preço chega à proteção */
      protection: Order;
    };

/** Agrupa as pernas com o mesmo `group_id` numa entrada só; a perna sem a irmã na lista segue avulsa. */
export function myOrderEntriesOf(orders: Order[]): MyOrderEntry[] {
  const entries: MyOrderEntry[] = [];
  const placed = new Set<string>();
  for (const order of orders) {
    if (placed.has(order.id)) continue;
    const sister =
      order.group_id === null
        ? undefined
        : orders.find((other) => other.id !== order.id && other.group_id === order.group_id);
    if (!sister) {
      entries.push({ kind: "single", order });
      continue;
    }
    placed.add(sister.id);
    const [target, protection] = order.order_type === "limit" ? [order, sister] : [sister, order];
    entries.push({ kind: "pair", target, protection });
  }
  return entries;
}
