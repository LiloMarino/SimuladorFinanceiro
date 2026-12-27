/** Quantos bots da sala a regra pode pôr a fundar empresa. */
export const BOT_COMPANY_OPTIONS = [0, 1, 2, 3];

/** O aviso da regra quando a sala não tem os bots que ela pede; nulo quando tem. */
export function botCompanyWarning(requested: number, bots: number): string | null {
  if (requested <= bots) return null;
  if (bots === 0) return "A sala não tem bot: nenhuma empresa de bot vai existir.";
  const founded =
    bots === 1 ? "só 1 empresa de bot vai ser fundada" : `só ${bots} empresas de bot vão ser fundadas`;
  return `A sala tem ${bots} ${bots === 1 ? "bot" : "bots"}: ${founded}.`;
}
