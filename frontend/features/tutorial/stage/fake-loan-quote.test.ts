import { describe, expect, it } from "vitest";
import { fakeLoanQuote } from "./fake-loan-quote";

describe("simulação do empréstimo do exemplo", () => {
  it("dá a parcela, o juro e o total do texto do tópico, em 24 e em 12 meses", () => {
    const longer = fakeLoanQuote(50_000, 24);
    expect(longer).toMatchObject({ installment: "2402.01", total_interest: "7648.30", total_paid: "57648.30" });

    const shorter = fakeLoanQuote(50_000, 12);
    expect(shorter).toMatchObject({ installment: "4490.72", total_interest: "3888.62", total_paid: "53888.62" });
  });

  it("a última parcela paga o que sobra do saldo, que termina zerado", () => {
    const { schedule } = fakeLoanQuote(50_000, 24);
    expect(schedule).toHaveLength(24);
    expect(schedule.at(-1)).toMatchObject({ payment: "2402.07", balance: "0.00" });
  });

  it("a dívida nova entra na alavancagem e na nota projetada, que continua A", () => {
    const quote = fakeLoanQuote(50_000, 24);
    expect(Number(quote.leverage_after)).toBeCloseTo(0.1);
    expect(quote).toMatchObject({ projected_grade: "A", projected_points: 72 });
  });
});
