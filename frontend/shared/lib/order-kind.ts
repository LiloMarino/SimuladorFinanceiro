import type { OrderType } from "@/types";

/** O tipo da ordem como a tela o nomeia. */
export const ORDER_KIND_LABEL: Record<OrderType, string> = {
  market: "a mercado",
  limit: "limitada",
  stop: "stop",
  stop_limit: "stop limitada",
};

/** A ordem tem gatilho: espera o preço tocar um valor antes de ir ao livro. */
export const hasTrigger = (kind: OrderType) => kind === "stop" || kind === "stop_limit";

/** A ordem tem preço limite próprio. */
export const hasLimit = (kind: OrderType) => kind === "limit" || kind === "stop_limit";

/** A ordem fica aberta depois do envio, e por isso tem validade. */
export const staysOpen = (kind: OrderType) => kind !== "market";
