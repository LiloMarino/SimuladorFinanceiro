import { describe, expect, it } from "vitest";
import type { BankHistory } from "@/types";
import { closedYears, dividendYield, lateSeries, profitBars, windowed, worstLate, yearSummary } from "./bank-history";

const month = (date: string, extra: Partial<BankHistory["months"][number]>) =>
  ({
    month: date,
    profit: "0",
    payout: "0",
    losses: "0",
    credit: "1000",
    overdue: "0",
    ...extra,
  }) as BankHistory["months"][number];

const months = [
  month("2012-11-01", { overdue: null, profit: "100", payout: "40" }),
  month("2012-12-01", { overdue: "14", profit: "-50" }),
  month("2013-01-01", { overdue: "3", profit: "200", payout: "80", losses: "7" }),
];

describe("histórico do banco", () => {
  it("começa o atraso no primeiro mês que o guarda e acha o pior", () => {
    const series = lateSeries(months);
    expect(series.map((item) => item.month)).toEqual(["2012-12-01", "2013-01-01"]);
    expect(worstLate(series)).toEqual({ month: "2012-12-01", late: 0.014 });
    expect(worstLate(lateSeries([month("2013-01-01", {})]))).toBeNull();
  });

  it("soma o ano e monta as barras", () => {
    expect(closedYears(months)).toEqual([2012, 2013]);
    expect(yearSummary(months, 2012)).toEqual({ profit: 50, payout: 40, closed: 2 });
    expect(profitBars(months)[2]).toEqual({ month: "2013-01-01", total: 200, part: 80, extra: 7 });
    expect(
      windowed(
        Array.from({ length: 20 }, (_, index) => index),
        "year",
      ),
    ).toHaveLength(12);
  });

  it("divide os dividendos pelo valor do banco na bolsa", () => {
    // 120 de dividendos sobre 100 ações a R$ 12,00
    expect(dividendYield(months, "12", "100")).toBeCloseTo(0.1);
    expect(dividendYield(months, null, "100")).toBeNull();
    expect(dividendYield([], "12", "100")).toBeNull();
  });
});
