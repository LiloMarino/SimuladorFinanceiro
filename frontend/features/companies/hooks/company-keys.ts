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
};
