import type { News, NewsLevel, NotificationSettings } from "@/types";

/**
 * O nível que o jogador dá à manchete: o do tipo, ou desligado quando o tipo só vale para ativos da
 * carteira e a manchete não cita nenhum deles.
 */
export function levelFor<Level extends NewsLevel | undefined>(
  level: Level,
  onlyHeld: boolean,
  tickers: readonly string[],
  held: ReadonlySet<string>,
): Level | "OFF" {
  return onlyHeld && !tickers.some((ticker) => held.has(ticker)) ? "OFF" : level;
}

/** O nível da manchete pelas preferências de notificação do jogador: o que o Jornal, a janela e o gráfico do ativo seguem. */
export function newsLevelOf(preferences: NotificationSettings, item: News, held: ReadonlySet<string>) {
  return levelFor(
    preferences.news[item.news_type],
    preferences.news_held_only[item.news_type] ?? false,
    item.tickers,
    held,
  );
}
