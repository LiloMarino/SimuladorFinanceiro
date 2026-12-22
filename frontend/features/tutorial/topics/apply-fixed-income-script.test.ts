import { describe, expect, it } from "vitest";
import { topicList } from "../lib/topics";
import { fakeRedemptionQuote } from "../stage/fake-fixed-income";
import {
  AMOUNT,
  CASHOUT,
  DONE,
  EARLY_CLOCK,
  EARLY_CLOCK_DAYS,
  EARLY_FIELD,
  EARLY_TAXES,
  INVEST,
  LATE_CLOCK,
  LATE_CLOCK_MONTHS,
  LATE_FIELD,
  LATE_TAXES,
  LIST,
  OPEN,
} from "../lib/apply-timeline";
import { REDEEM_TEXT, TARGETS } from "./apply-fixed-income-script";

const topic = topicList.find((item) => item.id === "apply-fixed-income");
const stepOf = (beat: number) => topic?.beats[beat]?.step;
const reais = (value: string | null | undefined) =>
  `R$ ${Number(value).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

describe("passo a passo de aplicar em renda fixa", () => {
  it("cada trecho da animação pertence ao passo do texto que ele mostra", () => {
    expect([LIST].map(stepOf)).toEqual([0]);
    expect([OPEN, AMOUNT, INVEST].map(stepOf)).toEqual([1, 1, 1]);
    expect([EARLY_CLOCK, EARLY_CLOCK + EARLY_CLOCK_DAYS, EARLY_FIELD, EARLY_TAXES].map(stepOf)).toEqual([2, 2, 2, 2]);
    expect([LATE_CLOCK, LATE_CLOCK + LATE_CLOCK_MONTHS, LATE_FIELD, LATE_TAXES].map(stepOf)).toEqual([3, 3, 3, 3]);
    expect([CASHOUT, DONE].map(stepOf)).toEqual([4, 4]);
  });

  it("todo trecho da linha do tempo tem alvo", () => {
    topic?.beats.forEach((_, beat) => expect(TARGETS[beat]).toBeDefined());
  });

  it("o cursor clica no campo de valor e em Resgatar tudo; a confirmação aparece sem cursor", () => {
    expect([AMOUNT, EARLY_FIELD, LATE_FIELD, CASHOUT].map((beat) => TARGETS[beat]?.click)).toEqual([
      true,
      true,
      true,
      true,
    ]);
    expect(TARGETS[DONE]?.cursor).toBe(false);
  });

  it("o campo de resgate recebe o líquido que o título devolve", () => {
    expect(REDEEM_TEXT.early).toBe("500439");
    expect(REDEEM_TEXT.late).toBe("547504");
  });

  it("os valores do texto são os que o resgate do exemplo calcula", () => {
    const steps = topic?.steps.join(" ") ?? "";
    for (const scenario of ["early", "late"] as const) {
      const quote = fakeRedemptionQuote(scenario, Number(REDEEM_TEXT[scenario]) / 100);
      for (const value of [quote.gross_amount, quote.yield_amount, quote.income_tax, quote.net_amount]) {
        expect(steps).toContain(reais(value));
      }
    }
    expect(steps).toContain(reais(fakeRedemptionQuote("early", 5004.39).iof));
    expect(steps).toContain("66%");
    expect(steps).toContain("22,5%");
    expect(steps).toContain("17,5%");
  });
});
