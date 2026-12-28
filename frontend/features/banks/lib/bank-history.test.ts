import { describe, expect, it } from "vitest";
import type { BankHistory } from "@/types";
import {
  closedYears,
  dividendYield,
  lateSeries,
  lossSentence,
  profitBars,
  rateSentence,
  rateSeries,
  windowed,
  worstLate,
  yearLines,
  yearSummary,
} from "./bank-history";

const month = (date: string, extra: Partial<BankHistory["months"][number]>) =>
  ({
    month: date,
    profit: "0",
    payout: "0",
    losses: "0",
    credit: "1000",
    overdue: "0",
    interest_income: "0",
    cash_interest: "0",
    operating_cost: "0",
    deposit_interest: "0",
    securities_interest: "0",
    tax: "0",
    deposits: "0",
    securities: "0",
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

  it("soma a conta do ano parte por parte e fecha no lucro", () => {
    // Novembro: 1000 + 50 − 380 − 120 − 90 − 207 = 253; dezembro: 800 + 0 − 300 − 100 − 500 − 0 = −100
    const year = [
      month("2012-11-01", {
        interest_income: "1000",
        cash_interest: "50",
        deposit_interest: "300",
        securities_interest: "80",
        operating_cost: "120",
        losses: "90",
        tax: "207",
        profit: "253",
      }),
      month("2012-12-01", {
        interest_income: "800",
        deposit_interest: "300",
        operating_cost: "100",
        losses: "500",
        profit: "-100",
      }),
    ];
    const lines = yearLines(year, 2012);

    expect(lines.map((line) => line.value)).toEqual([1800, 50, -680, -220, -590, -207]);
    expect(lines.reduce((total, line) => total + line.value, 0)).toBe(yearSummary(year, 2012).profit);
    expect(yearLines(year, 2011)).toEqual([]);
  });

  describe("causa do prejuízo", () => {
    // [juro recebido, juro pago, custo, calote] do ano; o imposto e o caixa ficam zerados
    const sentence = (received: number, paid: number, operating: number, losses: number) =>
      lossSentence([
        { key: "received", value: received },
        { key: "paid", value: -paid },
        { key: "operating", value: -operating },
        { key: "losses", value: -losses },
      ])?.replaceAll("\u00a0", " ");

    it("fica calada no ano de lucro", () => {
      expect(sentence(1000, 600, 100, 200)).toBeUndefined();
    });

    it("aponta o gasto que sozinho passa da diferença de juros", () => {
      expect(sentence(1000, 600, 100, 500)).toBe(
        "O calote levou R$ 500,00, mais do que a diferença entre o juro recebido e o pago.",
      );
    });

    it("aponta o maior gasto quando só a soma passa da diferença", () => {
      expect(sentence(1000, 600, 150, 300)).toBe(
        "O calote levou R$ 300,00, o maior gasto: somado aos outros, passa da diferença entre o juro recebido e o pago.",
      );
    });

    it("aponta o juro quando o pago passa do recebido por mais que os gastos", () => {
      expect(sentence(500, 900, 100, 200)).toBe("O banco pagou R$ 400,00 de juro a mais do que recebeu.");
      expect(sentence(500, 600, 100, 300)).toBe("O calote levou R$ 300,00, e o juro recebido nem cobriu o pago.");
    });
  });

  it("leva o juro do mês sobre o saldo médio a um ano", () => {
    // Crédito médio de 1.000 e captado médio de 2.000: 2% e 1% ao mês
    const series = rateSeries([
      month("2012-12-01", { credit: "800", deposits: "1500", securities: "300" }),
      month("2013-01-01", {
        credit: "1200",
        deposits: "1700",
        securities: "500",
        interest_income: "20",
        deposit_interest: "15",
        securities_interest: "5",
      }),
    ]);

    expect(series[0]).toEqual({ month: "2012-12-01", charged: null, paid: null, spread: null });
    // 1,02^12 − 1 = 26,8%; 1,01^12 − 1 = 12,7%
    expect(series[1]?.charged).toBeCloseTo(0.268242, 6);
    expect(series[1]?.paid).toBeCloseTo(0.126825, 6);
    expect(series[1]?.spread).toBe(14.1);
    expect(rateSentence(series)).toBe(
      "No último mês fechado, o banco cobrou 26,8% ao ano e pagou 12,7%: 14,1 pontos de diferença.",
    );
  });

  it("deixa nulo o juro sem saldo médio", () => {
    const series = rateSeries([month("2012-12-01", { credit: "0" }), month("2013-01-01", { credit: "0" })]);

    expect(series[1]).toEqual({ month: "2013-01-01", charged: null, paid: null, spread: null });
  });
});
