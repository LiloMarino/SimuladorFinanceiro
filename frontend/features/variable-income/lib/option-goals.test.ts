import { describe, expect, it } from "vitest";
import type { OptionSeriesPage } from "@/types";
import { EMPTY_OPTION_DRAFT, matchesOptionOrder, resolveOptionChoice } from "./option-goals";

const series = (kind: "CALL" | "PUT", strike: string, distance: string | null) => ({
  code: `PETR${kind}${strike}`,
  kind,
  expiry: "2021-02-19",
  strike,
  distance,
  distance_label: null,
  price: "0.46",
  buy_price: "0.47",
  sell_price: "0.45",
  strike_gap: "0.05",
  exercise_chance: "0.3",
  buy_gain_chance: "0.25",
  sell_gain_chance: "0.75",
  guarantee_per_lot: "0",
  held_quantity: "0",
  held_covered: "0",
});

const table = [
  series("PUT", "27.00", "-0.10"),
  series("PUT", "28.50", "-0.05"),
  series("PUT", "30.00", "0"),
  series("CALL", "30.00", "0"),
  series("CALL", "31.50", "0.05"),
  series("CALL", "33.00", "0.10"),
  series("CALL", "25.00", null),
];

const page = (shares: string, freeShares = shares, unprotected = shares): OptionSeriesPage => ({
  ticker: "PETR4",
  refusal: null,
  missing_sessions: 0,
  spot: "30.04",
  volatility: "0.4",
  rate: "0.02",
  lot: "100",
  shares,
  free_shares: freeShares,
  unprotected_shares: unprotected,
  expiries: [
    { expiry: "2021-01-15", sessions_left: 8, series: table },
    { expiry: "2021-02-19", sessions_left: 33, series: table },
  ],
});

describe("resolveOptionChoice", () => {
  it("abre protegendo as ações, no segundo prazo e 5% abaixo do preço", () => {
    const choice = resolveOptionChoice(EMPTY_OPTION_DRAFT, page("450"));

    expect(choice.goal).toBe("protect");
    expect(choice.order).toEqual({
      ticker: "PETR4",
      kind: "PUT",
      expiry: "2021-02-19",
      strike: "28.50",
      action: "buy",
      quantity: 400,
    });
  });

  it("sem ações, abre na alta com uma call 5% acima e um lote", () => {
    const choice = resolveOptionChoice(EMPTY_OPTION_DRAFT, page("0"));

    expect(choice.goal).toBe("rise");
    expect(choice.order).toMatchObject({ kind: "CALL", strike: "31.50", action: "buy", quantity: 100 });
  });

  it("protege só as ações que ainda não têm proteção", () => {
    const choice = resolveOptionChoice(EMPTY_OPTION_DRAFT, page("450", "450", "200"));

    expect(choice.goal).toBe("protect");
    expect(choice.order).toMatchObject({ kind: "PUT", quantity: 200 });
  });

  it("com todas as ações protegidas, a proteção escolhida volta ao objetivo padrão", () => {
    const draft = { ...EMPTY_OPTION_DRAFT, goal: "protect" as const, strike: "28.50", quantity: 400 };
    const choice = resolveOptionChoice(draft, page("400", "400", "0"));

    expect(choice.goal).toBe("rise");
    expect(choice.order).toMatchObject({ kind: "CALL", strike: "31.50", quantity: 100 });
  });

  it("vender a promessa usa o que foi escolhido, com as ações livres na alta", () => {
    const call = resolveOptionChoice({ ...EMPTY_OPTION_DRAFT, goal: "earn" }, page("400", "300"));
    const put = resolveOptionChoice({ ...EMPTY_OPTION_DRAFT, goal: "earn", earnKind: "PUT" }, page("400", "300"));

    expect(call.order).toMatchObject({ kind: "CALL", action: "sell", quantity: 300 });
    expect(put.order).toMatchObject({ kind: "PUT", action: "sell", quantity: 100 });
  });

  it("fica na série mais próxima quando o preço escolhido sai da tabela", () => {
    const choice = resolveOptionChoice({ ...EMPTY_OPTION_DRAFT, goal: "fall", strike: "29.90" }, page("0"));

    expect(choice.chosen?.strike).toBe("30.00");
  });

  it("deixa de fora a série que só existe por já estar na carteira", () => {
    const choice = resolveOptionChoice({ ...EMPTY_OPTION_DRAFT, goal: "rise" }, page("0"));

    expect(choice.series.map((item) => item.strike)).toEqual(["30.00", "31.50", "33.00"]);
  });
});

describe("matchesOptionOrder", () => {
  const order = resolveOptionChoice(EMPTY_OPTION_DRAFT, page("400")).order!;

  it("compara preço e quantidade como número", () => {
    expect(matchesOptionOrder({ ...order, strike: "28.5", quantity: "400.0" }, order)).toBe(true);
    expect(matchesOptionOrder({ ...order, strike: "28.5", quantity: "500" }, order)).toBe(false);
  });
});
