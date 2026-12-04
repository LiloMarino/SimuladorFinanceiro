import { describe, expect, it } from "vitest";
import type { News, NewsType, NotificationSettings } from "@/types";
import { dayHeadlines, visibleNews } from "./chart-news";

const headline = (id: number, partial: Partial<News> = {}): News => ({
  id,
  news_date: "2020-01-02",
  news_type: "STRONG_MOVE",
  headline: `Manchete ${id}`,
  dek: null,
  tickers: ["PETR4"],
  party_abbrs: [],
  change_pct: null,
  ...partial,
});

const preferences = (
  news: Partial<Record<NewsType, string>>,
  news_held_only: Partial<Record<NewsType, boolean>> = {},
) => ({ news_position: "BOTTOM_LEFT", news, news_held_only, toasts: {} }) as unknown as NotificationSettings;

describe("visibleNews", () => {
  it("tira o tipo que o jogador desligou no Jornal", () => {
    const items = [headline(1), headline(2, { news_type: "WEEK_HIGH" })];

    const shown = visibleNews(items, preferences({ STRONG_MOVE: "JOURNAL", WEEK_HIGH: "OFF" }), new Set());

    expect(shown.map((item) => item.id)).toEqual([1]);
  });

  it("o tipo só da carteira aparece para quem tem o ativo e some para quem não tem", () => {
    const only = preferences({ STRONG_MOVE: "JOURNAL" }, { STRONG_MOVE: true });

    expect(visibleNews([headline(1)], only, new Set(["PETR4"]))).toHaveLength(1);
    expect(visibleNews([headline(1)], only, new Set(["VALE3"]))).toHaveLength(0);
  });

  it("a manchete que cita outro ativo da carteira também vale no tipo só da carteira", () => {
    const only = preferences({ MEASURE_VOTED: "JOURNAL" }, { MEASURE_VOTED: true });
    const item = headline(1, { news_type: "MEASURE_VOTED", tickers: ["PETR4", "VALE3"] });

    expect(visibleNews([item], only, new Set(["VALE3"]))).toHaveLength(1);
  });
});

describe("dayHeadlines", () => {
  const items = [1, 2, 3, 4, 5].map((id) => headline(id));

  it("lista até 3 manchetes do dia e resume o resto", () => {
    const day = dayHeadlines([...items, headline(6, { news_date: "2020-01-03" })], "2020-01-02");

    expect(day.shown.map((item) => item.id)).toEqual([1, 2, 3]);
    expect(day.more).toBe(2);
  });

  it("com até 3 manchetes não há mais nada a resumir", () => {
    expect(dayHeadlines(items.slice(0, 3), "2020-01-02")).toMatchObject({ more: 0 });
    expect(dayHeadlines(items, "2020-02-01")).toEqual({ shown: [], more: 0 });
  });
});
