import { describe, expect, it } from "vitest";
import type { News, NotificationSettings } from "@/types";
import { levelFor, newsLevelOf } from "./news-level";

describe("levelFor", () => {
  const held = new Set(["PETR4"]);

  it("mantém o nível do tipo quando o filtro de carteira está desligado", () => {
    expect(levelFor("JOURNAL", false, ["VALE3"], held)).toBe("JOURNAL");
  });

  it("com o filtro ligado, só a manchete de um ativo da carteira mantém o nível", () => {
    expect(levelFor("WINDOW", true, ["VALE3", "PETR4"], held)).toBe("WINDOW");
    expect(levelFor("WINDOW", true, ["VALE3"], held)).toBe("OFF");
    expect(levelFor("WINDOW", true, [], held)).toBe("OFF");
  });

  it("a emissão de uma gestora segue o ticker da cota: o cotista mantém o nível e quem não tem a cota perde", () => {
    const quotaHolder = new Set(["AURO11"]);
    expect(levelFor("JOURNAL", true, ["AURO11"], quotaHolder)).toBe("JOURNAL");
    expect(levelFor("JOURNAL", true, ["AURO11"], held)).toBe("OFF");
  });
});

describe("newsLevelOf", () => {
  const held = new Set(["PETR4"]);
  const preferences = {
    news_position: "BOTTOM_LEFT",
    news: { STRONG_MOVE: "JOURNAL", PARTY_LIFE: "OFF", MEASURE_VOTED: "WINDOW" },
    news_held_only: { MEASURE_VOTED: true },
    toasts: {},
  } as unknown as NotificationSettings;
  const headline = (news_type: News["news_type"], tickers: string[]): News => ({
    id: 1,
    news_date: "2020-01-02",
    news_type,
    headline: "Manchete",
    dek: null,
    tickers,
    party_abbrs: [],
    change_pct: null,
  });

  it("devolve o nível que o jogador deu ao tipo", () => {
    expect(newsLevelOf(preferences, headline("STRONG_MOVE", ["VALE3"]), held)).toBe("JOURNAL");
    expect(newsLevelOf(preferences, headline("PARTY_LIFE", ["PETR4"]), held)).toBe("OFF");
  });

  it("o tipo só da carteira vale quando o jogador tem o ativo citado", () => {
    expect(newsLevelOf(preferences, headline("MEASURE_VOTED", ["PETR4"]), held)).toBe("WINDOW");
    expect(newsLevelOf(preferences, headline("MEASURE_VOTED", ["VALE3"]), held)).toBe("OFF");
  });
});
