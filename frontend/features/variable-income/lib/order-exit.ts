import { displayMoney, displaySignedPercent } from "@/shared/lib/utils/display";
import type { Order, Position } from "@/types";

/** Ações da posição fora de qualquer ordem aberta e de empréstimo: a quantidade que a saída em par pode proteger. */
export function freeSharesOf(position: Pick<Position, "size" | "reserved" | "lending"> | null | undefined): number {
  if (!position) return 0;
  const lent = position.lending ? Number(position.lending.lent) : 0;
  return Math.max(0, Number(position.size) - Number(position.reserved) - lent);
}

/** O que impede cada preço da saída em par: o alvo fica acima de hoje e a proteção, abaixo. */
export type ExitErrors = { target: string | null; protection: string | null };

export function exitErrorsOf(
  targetPrice: number | null,
  protectionPrice: number | null,
  todayPrice: number,
): ExitErrors {
  return {
    target:
      targetPrice !== null && targetPrice <= todayPrice
        ? `O alvo vende quando o preço sobe: ele fica acima de hoje (${displayMoney(todayPrice)}).`
        : null,
    protection:
      protectionPrice !== null && protectionPrice >= todayPrice
        ? `A proteção vende quando o preço cai: ela fica abaixo de hoje (${displayMoney(todayPrice)}).`
        : null,
  };
}

/** A distância do preço até o de hoje, como o campo a mostra ("+10,7% de hoje"); nulo sem preço digitado. */
export function distanceFromToday(price: number | null, todayPrice: number): string | null {
  if (price === null || todayPrice <= 0) return null;
  return `${displaySignedPercent(price / todayPrice - 1, 1)} de hoje`;
}

/** O resultado da saída em cada desfecho, sobre o preço médio da posição. */
export type ExitScenario = { total: number; result: number };

export function exitScenariosOf(
  quantity: number,
  averagePrice: number,
  targetPrice: number,
  protectionPrice: number,
): { target: ExitScenario; protection: ExitScenario } {
  const scenario = (price: number): ExitScenario => ({
    total: price * quantity,
    result: (price - averagePrice) * quantity,
  });
  return { target: scenario(targetPrice), protection: scenario(protectionPrice) };
}

/** As duas pernas de uma saída em par aberta, ou a ordem avulsa. */
export type MyOrderEntry =
  | { kind: "single"; order: Order }
  | {
      kind: "pair";
      /** A perna limitada que vende no alvo; guarda a reserva do par */
      target: Order;
      /** A perna stop que vende a mercado na queda */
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
