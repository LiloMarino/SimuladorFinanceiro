import type { OrderType } from "@/types";

/** O tipo da ordem como a tela o nomeia. */
export const ORDER_KIND_LABEL: Record<OrderType, string> = {
  market: "a mercado",
  limit: "limitada",
  stop: "stop",
  stop_limit: "stop limitada",
};

/** O nome da saída em par: alvo e proteção armados juntos, em que uma execução cancela a outra. */
export const OCO_LABEL = "OCO";

/** A ordem tem gatilho: espera o preço tocar um valor antes de ir ao livro. */
export const hasTrigger = (kind: OrderType) => kind === "stop" || kind === "stop_limit";

/** A ordem tem preço limite próprio. */
export const hasLimit = (kind: OrderType) => kind === "limit" || kind === "stop_limit";

/** Como a ordem executa: ao preço de mercado ou só no preço limite. */
export type OrderExecution = "market" | "limit";

/** O tipo da ordem que a execução e a chave do gatilho formam. */
export function orderKindOf(execution: OrderExecution, triggered: boolean): OrderType {
  if (!triggered) return execution;
  return execution === "limit" ? "stop_limit" : "stop";
}
