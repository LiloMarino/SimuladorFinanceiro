/** Ids dos tópicos do Como jogar, na ordem da lista; o registro em features/tutorial tem um tópico para cada. */
export const TOPIC_IDS = [
  "investment-options",
  "compound-interest",
  "risk-return",
  "diversification",
  "real-return",
  "cdi-benchmark",
  "liquidity",
  "buy-stock",
  "order-types",
  "limit-buy",
  "leverage",
  "margin-buy",
  "short-sell",
  "moving-averages",
  "reading-averages",
  "forced-loss-cut",
  "take-loan",
  "risk-rating",
  "correlation",
] as const;

export type TopicId = (typeof TOPIC_IDS)[number];
