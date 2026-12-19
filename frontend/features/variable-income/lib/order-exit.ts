import type { AmountMode } from "@/shared/lib/amount-shortcuts";
import { normalizeNumberString } from "@/shared/lib/utils";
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

/** O preço que separa o alvo da proteção e o nome dele na tela: hoje, ou o limite da ordem de entrada. */
export type ExitReference = { label: string; from: string; name: string };

export const TODAY_REFERENCE: ExitReference = { label: "Hoje", from: "de hoje", name: "o preço de hoje" };
export const LIMIT_REFERENCE: ExitReference = { label: "Limite", from: "do limite", name: "o limite" };

type ExitPrices = {
  action: OrderAction;
  targetPrice: number | null;
  protectionPrice: number | null;
  /** O preço de referência: o último fechamento, ou o limite da entrada com saída anexada */
  todayPrice: number;
  reference?: ExitReference;
  /** O preço de chamada da operação alavancada: a proteção fica do lado de cá dele */
  callPrice: number | null;
};

export function exitErrorsOf({
  action,
  targetPrice,
  protectionPrice,
  todayPrice,
  callPrice,
  reference = TODAY_REFERENCE,
}: ExitPrices): ExitErrors {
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
    ? `O alvo vende quando o preço sobe: ele fica acima ${reference.from} (${today}).`
    : `O alvo recompra quando o preço cai: ele fica abaixo ${reference.from} (${today}).`;
  const protectionText = selling
    ? `A proteção vende quando o preço cai: ela fica abaixo ${reference.from} (${today}).`
    : `A proteção recompra quando o preço sobe: ela fica acima ${reference.from} (${today}).`;
  return {
    target: targetWrongSide ? targetText : null,
    protection: protectionWrongSide ? protectionText : beyondCall ? callText : null,
  };
}

/** A distância do preço até a referência, como o campo a mostra ("+10,7% de hoje"); nulo sem preço digitado. */
export function distanceFromToday(
  price: number | null,
  todayPrice: number,
  reference: ExitReference = TODAY_REFERENCE,
): string | null {
  if (price === null || todayPrice <= 0) return null;
  return `${displaySignedPercent(price / todayPrice - 1, 1)} ${reference.from}`;
}

/** As duas pernas da saída em par: o alvo realiza lucro e a proteção limita a perda. */
export type ExitLeg = "target" | "protection";

/** O preço médio da posição, a base da porcentagem; nulo sem posição ou sem preço médio. */
export function exitBaseOf(position: Pick<Position, "avg_price"> | null | undefined): number | null {
  const average = position ? Number(position.avg_price) : 0;
  return average > 0 ? average : null;
}

/** O modo que vale na perna: a porcentagem precisa da base, e sem ela o campo fica em reais. */
export const exitModeOf = (mode: AmountMode, base: number | null): AmountMode => (base === null ? "money" : mode);

/**
 * O preço de saída que dá `percent` de resultado sobre a `base`, em centavos.
 * O resultado tem sinal de lucro: na venda o lucro está acima da base, na recompra da venda a descoberto, abaixo.
 */
export function exitPriceFromPercent(action: OrderAction, percent: number, base: number): number {
  const direction = action === "sell" ? 1 : -1;
  return Math.round(base * (1 + (direction * percent) / 100) * 100) / 100;
}

/** O resultado em % de sair a `price` sobre a `base`, com sinal de lucro; inverso de `exitPriceFromPercent`. */
export function exitPercentFromPrice(action: OrderAction, price: number, base: number): number {
  const direction = action === "sell" ? 1 : -1;
  return direction * (price / base - 1) * 100;
}

/**
 * O resultado em % que o texto digitado descreve; nulo sem número.
 * Sem sinal vale o da perna (alvo lucro, proteção perda); "+" e "-" valem como escritos.
 */
export function parseExitPercent(text: string, leg: ExitLeg): number | null {
  const trimmed = text.trim();
  const explicit = /^[+\-−–]/.exec(trimmed)?.[0];
  const digits = normalizeNumberString(explicit ? trimmed.slice(1) : trimmed);
  const magnitude = Number(digits);
  if (digits === "" || !Number.isFinite(magnitude)) return null;
  const sign = explicit === undefined ? (leg === "target" ? 1 : -1) : explicit === "+" ? 1 : -1;
  return sign * Math.abs(magnitude);
}

/** O resultado em % como o campo o escreve: sinal explícito e uma casa ("+2,0", "-2,0"). */
export function formatExitPercent(percent: number): string {
  const rounded = Math.round(percent * 10) / 10;
  return `${rounded < 0 ? "-" : "+"}${Math.abs(rounded).toFixed(1).replace(".", ",")}`;
}

type ExitTextContext = { text: string; leg: ExitLeg; action: OrderAction; base: number | null };

/** O preço em reais que o texto da perna descreve no `mode`; nulo sem número ou sem preço positivo. */
export function exitPriceOfText({ text, mode, leg, action, base }: ExitTextContext & { mode: AmountMode }) {
  if (base === null || mode === "money") return Number(normalizeNumberString(text)) || null;
  const percent = parseExitPercent(text, leg);
  if (percent === null) return null;
  return exitPriceFromPercent(action, percent, base) || null;
}

/** O texto da perna escrito no outro modo: R$ → % (uma casa) e % → R$ (duas casas); texto sem número fica como está. */
export function convertExitText(context: ExitTextContext & { from: AmountMode; to: AmountMode }): string {
  const { text, from, to, leg, action, base } = context;
  if (from === to || base === null) return text;
  const price = exitPriceOfText({ text, mode: from, leg, action, base });
  if (price === null) return text;
  return to === "percent"
    ? formatExitPercent(exitPercentFromPrice(action, price, base))
    : price.toFixed(2).replace(".", ",");
}

/** A perna da saída anexada à ordem de entrada, como a API a devolve. */
export type AttachedExitLeg = NonNullable<Order["attached_exit"]>["target"];

/** O valor da perna como a lista de ordens o mostra: o preço em reais, ou o resultado em % sobre o preço médio da execução. */
export const attachedLegText = (leg: AttachedExitLeg): string =>
  leg.mode === "price" ? displayMoney(leg.value) : displaySignedPercent(leg.value / 100, 1);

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
