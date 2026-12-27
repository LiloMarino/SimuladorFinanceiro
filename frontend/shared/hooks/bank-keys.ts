/** Chaves de query dos bancos: tudo vive debaixo de ["banks"]. */
export const bankKeys = {
  all: () => ["banks"] as const,
  room: () => ["banks", "room"] as const,
  panel: (bankId: number) => ["banks", "panel", bankId] as const,
  // A virada fecha um mês: a chave leva o mês corrente, e o histórico é lido de novo
  months: (bankId: number, currentMonth: string) => ["banks", "months", bankId, currentMonth] as const,
  tickerCheck: (ticker: string) => ["banks", "ticker-check", ticker] as const,
  capturePreview: (bankId: number, product: string, rate: number) =>
    ["banks", "capture-preview", bankId, product, rate] as const,
  // O juro de cada nota e o caixa do banco são os do dia: a data da partida entra na chave
  lendingPreview: (bankId: number, params: string, currentDate: string) =>
    ["banks", "lending-preview", bankId, params, currentDate] as const,
  shares: (bankId: number) => ["banks", "shares", bankId] as const,
  offerPreview: (bankId: number, quotas: number) => ["banks", "offer-preview", bankId, quotas] as const,
  issuancePreview: (bankId: number, quotas: number) => ["banks", "issuance-preview", bankId, quotas] as const,
  subscriptionPreview: (bankId: number, quotas: number) => ["banks", "subscription-preview", bankId, quotas] as const,
  buybackPreview: (bankId: number, quantity: number, maxPrice: string) =>
    ["banks", "buyback-preview", bankId, quantity, maxPrice] as const,
};
