/** Chaves de query das empresas: tudo vive debaixo de ["companies"]. */
export const companyKeys = {
  all: () => ["companies"] as const,
  room: () => ["companies", "room"] as const,
  ranking: () => ["companies", "ranking"] as const,
  panel: (companyId: number) => ["companies", "panel", companyId] as const,
  contracts: (companyId: number) => ["companies", "contracts", companyId] as const,
  // A virada fecha um mês: a chave leva o mês corrente, e o histórico é lido de novo
  months: (companyId: number, currentMonth: string) => ["companies", "months", companyId, currentMonth] as const,
  tickerCheck: (ticker: string) => ["companies", "ticker-check", ticker] as const,
  // A prévia é a do mês de hoje: a data da partida entra na chave
  planPreview: (companyId: number, params: string, currentDate: string) =>
    ["companies", "plan-preview", companyId, params, currentDate] as const,
  shares: (companyId: number) => ["companies", "shares", companyId] as const,
  offerPreview: (companyId: number, quotas: number) => ["companies", "offer-preview", companyId, quotas] as const,
  issuancePreview: (companyId: number, quotas: number) => ["companies", "issuance-preview", companyId, quotas] as const,
  subscriptionPreview: (companyId: number, quotas: number) =>
    ["companies", "subscription-preview", companyId, quotas] as const,
  buybackPreview: (companyId: number, quantity: number, maxPrice: string) =>
    ["companies", "buyback-preview", companyId, quantity, maxPrice] as const,
  debts: (companyId: number) => ["companies", "debt", companyId] as const,
  // A virada do mês muda a nota, o limite e o que está à venda: a chave leva o mês corrente
  debt: (companyId: number, currentMonth: string) => ["companies", "debt", companyId, currentMonth] as const,
  // A taxa e a nota saem do dia: a data da partida entra na chave
  debtPreview: (companyId: number, volume: string, termMonths: number, currentDate: string) =>
    ["companies", "debt-preview", companyId, volume, termMonths, currentDate] as const,
  // O que o jogador tem a receber da empresa que quebrou
  claims: (companyId: number) => ["companies", "claims", companyId] as const,
};
