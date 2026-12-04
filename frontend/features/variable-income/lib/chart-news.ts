import type { News, NotificationSettings } from "@/types";
import { newsLevelOf } from "@/shared/lib/news-level";

/** Quantas manchetes a caixa do dia lista antes de resumir o resto em "mais N". */
const HEADLINES_IN_BOX = 3;

/** As manchetes que o jogador não desligou no Jornal; o tipo só da carteira vale para quem tem o ativo citado. */
export function visibleNews(items: News[], preferences: NotificationSettings, held: ReadonlySet<string>) {
  return items.filter((item) => newsLevelOf(preferences, item, held) !== "OFF");
}

export type DayHeadlines = { shown: News[]; more: number };

/** As manchetes de um pregão para a caixa: as primeiras `HEADLINES_IN_BOX` e quantas ficaram de fora. */
export function dayHeadlines(items: News[], day: string): DayHeadlines {
  const ofDay = items.filter((item) => item.news_date === day);
  return { shown: ofDay.slice(0, HEADLINES_IN_BOX), more: Math.max(0, ofDay.length - HEADLINES_IN_BOX) };
}
