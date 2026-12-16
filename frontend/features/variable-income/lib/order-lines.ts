import { hasTrigger, ORDER_KIND_LABEL } from "@/shared/lib/order-kind";
import { displayMoney, displayQuantity, displaySignedMoney, displaySignedPercent } from "@/shared/lib/utils/display";
import type { Order, Position } from "@/types";
import { isOpenOrder } from "./order-book";
import { callPriceOf, myOrderEntriesOf } from "./order-exit";

/** O que cada linha da camada "Ordens e posição" representa. */
export type OrderLineKind = "target" | "protection" | "order" | "average" | "call";

/** O token de cor (hex, porque o canvas lê por getComputedStyle) de cada tipo de linha. */
export const ORDER_LINE_TOKEN: Record<OrderLineKind, `--${string}`> = {
  target: "--order-target-canvas",
  protection: "--order-protection-canvas",
  order: "--order-plain-canvas",
  average: "--average-price-canvas",
  call: "--margin-call-canvas",
};

/** O traço de cada tipo: ordens tracejadas, preço médio contínuo e chamada de margem pontilhada e mais grossa. */
export const ORDER_LINE_STROKE: Record<OrderLineKind, { dash: number[]; width: number }> = {
  target: { dash: [6, 4], width: 1.25 },
  protection: { dash: [6, 4], width: 1.25 },
  order: { dash: [6, 4], width: 1.25 },
  average: { dash: [], width: 1.25 },
  call: { dash: [2, 3], width: 2 },
};

/** A linha que está a até esta fração do preço de hoje entra na escala; a mais distante fica presa na borda. */
const NEAR_LIMIT = 0.15;

export type OrderLine = {
  key: string;
  kind: OrderLineKind;
  price: number;
  /** O nome da linha na etiqueta, na cor dela */
  title: string;
  /** O que vem depois do título na etiqueta: o que a ordem faz e o resultado se ela executar */
  parts: string[];
  /** O nome da linha na lista da camada */
  name: string;
  /** Só na chamada de margem: o lado do preço em que a posição é encerrada à força */
  hatch?: "above" | "below";
};

/** A posição e as ordens abertas do jogador nesta ação, mais o preço de hoje que mede a distância. */
export type OrderLinesSource = {
  orders: Order[];
  position: Position | undefined;
  todayPrice: number;
};

const signedResult = (value: number) => (value > 0 ? `+${displaySignedMoney(value)}` : displaySignedMoney(value));

/** O preço em que a ordem espera: o limite da limitada e o gatilho da stop. */
const priceOf = (order: Order) => (hasTrigger(order.order_type) ? order.trigger_price : order.limit_price);

/**
 * As linhas da camada: o preço médio (com posição), as ordens abertas e a chamada de margem
 * (com operação alavancada). As duas pernas da saída em par viram alvo e proteção, com o
 * resultado em R$ se executarem; a ordem avulsa não tem resultado.
 */
export function orderLinesOf(orders: Order[], position: Position | undefined): OrderLine[] {
  const size = position ? Number(position.size) : 0;
  const average = position ? Number(position.avg_price) : 0;
  const lines: OrderLine[] = [];

  // Na posição comprada o lucro é vender acima do preço médio; na vendida, recomprar abaixo dele
  const resultOf = (price: number, quantity: number) =>
    size === 0 ? null : (size > 0 ? price - average : average - price) * quantity;

  const leg = (order: Order, kind: "target" | "protection", title: string) => {
    const price = priceOf(order);
    if (price === null) return;
    const result = resultOf(price, Number(order.remaining));
    const action = `${order.action === "sell" ? "vende" : "recompra"} ${displayQuantity(order.remaining)}`;
    lines.push({
      key: order.id,
      kind,
      price,
      title,
      parts: result === null ? [action] : [action, signedResult(result)],
      name: `${title} · ${action}`,
    });
  };

  if (size !== 0) {
    lines.push({
      key: "average",
      kind: "average",
      price: average,
      title: "Preço médio",
      parts: [`${displayQuantity(String(Math.abs(size)))} ações`],
      name: size < 0 ? "Preço médio da venda" : "Preço médio",
    });
  }

  for (const entry of myOrderEntriesOf(orders.filter(isOpenOrder))) {
    if (entry.kind === "pair") {
      leg(entry.target, "target", "Alvo");
      leg(entry.protection, "protection", "Proteção");
      continue;
    }
    const { order } = entry;
    const price = priceOf(order);
    if (price === null) continue;
    const title = `${order.action === "buy" ? "Compra" : "Venda"} ${ORDER_KIND_LABEL[order.order_type]}`;
    const quantity = displayQuantity(order.remaining);
    lines.push({ key: order.id, kind: "order", price, title, parts: [quantity], name: `${title} · ${quantity}` });
  }

  const call = callPriceOf(position);
  if (call !== null) {
    lines.push({
      key: "call",
      kind: "call",
      price: call,
      title: "Chamada de margem",
      parts: ["encerra a posição à força"],
      name: "Chamada de margem",
      hatch: position?.leverage?.side === "short" ? "above" : "below",
    });
  }
  return lines;
}

/** A distância do preço da linha ao de hoje, como fração (0,23 é 23% acima). */
export const distanceOf = (price: number, todayPrice: number) => price / todayPrice - 1;

/** A linha entra na escala do gráfico: está a até `NEAR_LIMIT` do preço de hoje. */
const isNear = (line: OrderLine, todayPrice: number) =>
  todayPrice > 0 && Math.abs(distanceOf(line.price, todayPrice)) <= NEAR_LIMIT;

/** A faixa de preço que as linhas próximas somam à escala; nula sem linha próxima. */
export function autoscaleRangeOf(lines: OrderLine[], todayPrice: number): { min: number; max: number } | null {
  const prices = lines.filter((line) => isNear(line, todayPrice)).map((line) => line.price);
  return prices.length === 0 ? null : { min: Math.min(...prices), max: Math.max(...prices) };
}

/** O lado da borda em que a linha fora da escala fica presa. */
export type Pin = "above" | "below";

export type LabelText = { title: string; rest: string };

/**
 * O texto da etiqueta: o título e o resto. A linha presa na borda leva a seta, o preço e a
 * distância ao de hoje ("▲ Alvo · vende 300 · +R$ 795,00 · R$ 15,00 (+23,0%)").
 */
export function labelOf(line: OrderLine, todayPrice: number, pin: Pin | null): LabelText {
  const parts = [...line.parts];
  if (pin !== null) {
    parts.push(`${displayMoney(line.price)} (${displaySignedPercent(distanceOf(line.price, todayPrice), 1)})`);
  }
  const arrow = pin === null ? "" : `${pin === "above" ? "▲" : "▼"} `;
  return { title: `${arrow}${line.title}`, rest: parts.join(" · ") };
}

/**
 * Afasta as etiquetas que se encostam: cada uma desce até guardar `gap` da de cima, e o
 * bloco inteiro sobe se passar de `bottom`. Devolve a altura de cada etiqueta, na ordem da entrada.
 */
export function stackLabels(positions: number[], gap: number, top: number, bottom: number): number[] {
  const order = positions.map((_, index) => index).sort((a, b) => (positions[a] ?? 0) - (positions[b] ?? 0));
  const placed = new Array<number>(positions.length).fill(0);
  let previous = Number.NEGATIVE_INFINITY;
  for (const [rank, index] of order.entries()) {
    const wanted = positions[index] ?? 0;
    placed[index] = rank === 0 ? Math.max(wanted, top) : Math.max(wanted, previous + gap);
    previous = placed[index] ?? 0;
  }
  const overflow = previous - bottom;
  return overflow > 0 ? placed.map((height) => height - overflow) : placed;
}
