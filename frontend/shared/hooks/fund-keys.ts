/** Chaves de query das gestoras: tudo vive debaixo de ["funds"], junto com a lista de contas do caixa. */
export const fundKeys = {
  all: () => ["funds"] as const,
  list: () => ["funds", "list"] as const,
  offers: () => ["funds", "offers"] as const,
  closed: (liveIds: number[]) => ["funds", "closed", ...liveIds] as const,
  leverageRules: () => ["funds", "leverage-rules"] as const,
  detail: (fundId: number) => ["funds", "detail", fundId] as const,
  tickerCheck: (ticker: string) => ["funds", "ticker-check", ticker] as const,
  issuancePreview: (fundId: number, quotas: number) => ["funds", "issuance-preview", fundId, quotas] as const,
  subscriptionPreview: (fundId: number, quotas: number) => ["funds", "subscription-preview", fundId, quotas] as const,
  directedPreview: (fundId: number, quotas: number) => ["funds", "directed-preview", fundId, quotas] as const,
  mergePreview: (fundId: number, daughterFundId: number) => ["funds", "merge-preview", fundId, daughterFundId] as const,
  buybackPreview: (fundId: number, quantity: number, maxPrice: string) =>
    ["funds", "buyback-preview", fundId, quantity, maxPrice] as const,
  audiencesPreview: (fundId: number, distributionRate: string) =>
    ["funds", "audiences-preview", fundId, distributionRate] as const,
  report: (fundId: number, month: string) => ["funds", "report", fundId, month] as const,
  // `closedOn` é o dia do último relatório: a virada do mês muda a chave e a tela busca de novo
  year: (fundId: number, closedOn: string | null, year: number | null) =>
    ["funds", "year", fundId, closedOn, year] as const,
  returns: (fundId: number, closedOn: string | null) => ["funds", "returns", fundId, closedOn] as const,
};
