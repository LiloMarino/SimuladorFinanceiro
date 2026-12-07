import { describe, expect, it } from "vitest";
import type { News } from "@/types";
import { dayHeadlines } from "./chart-news";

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
