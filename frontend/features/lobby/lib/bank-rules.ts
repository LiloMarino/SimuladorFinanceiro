/** Quantos bots da sala a regra pode pôr a fundar banco. */
export const BOT_BANK_OPTIONS = [0, 1, 2, 3];

/** O aviso da regra quando a sala não tem os bots que ela pede; nulo quando tem. */
export function botBankWarning(requested: number, bots: number): string | null {
  if (requested <= bots) return null;
  if (bots === 0) return "A sala não tem bot: nenhum banco de bot vai existir.";
  const founded = bots === 1 ? "só 1 banco de bot vai ser fundado" : `só ${bots} bancos de bot vão ser fundados`;
  return `A sala tem ${bots} ${bots === 1 ? "bot" : "bots"}: ${founded}.`;
}
