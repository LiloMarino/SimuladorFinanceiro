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
};
