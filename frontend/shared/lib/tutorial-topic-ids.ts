/** Ids dos tópicos do Como jogar, na ordem da lista; o registro em features/tutorial tem um tópico para cada. */
export const TOPIC_IDS = [
  "buy-stock",
  "order-types",
  "limit-buy",
  "leverage",
  "moving-averages",
  "reading-averages",
  "forced-loss-cut",
  "risk-rating",
  "correlation",
] as const;

export type TopicId = (typeof TOPIC_IDS)[number];
