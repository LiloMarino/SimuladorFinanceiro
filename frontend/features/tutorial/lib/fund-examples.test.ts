import { describe, expect, it } from "vitest";
import {
  FUND_INCOME,
  FUND_PREMIUM,
  fundIncomeExample,
  fundManagementFeeExample,
  fundMergerExample,
  fundPremiumExample,
} from "./fund-examples";

const cents = (value: number) => Math.round(value * 100) / 100;

describe("ágio e P/VP", () => {
  const example = fundPremiumExample();
  const sessions = [FUND_PREMIUM.bought, FUND_PREMIUM.returned, FUND_PREMIUM.cheap, FUND_PREMIUM.recovered];

  it("o preço vai a 110, volta a 100, cai a 90 e volta, com a cota valendo 100 nos mesmos pregões", () => {
    expect(sessions).toEqual([22, 40, 52, 72]);
    expect(sessions.map((session) => cents(example.price[session]!))).toEqual([110, 100, 90, 100]);
    expect(sessions.map((session) => cents(example.worth[session]!))).toEqual([100, 100, 100, 100]);
    expect(example.fair).toBe(100);
  });

  it("P/VP de 1,10 e 0,90, com 9,1% de perda numa compra e 11,1% de ganho na outra", () => {
    expect([cents(example.highRatio), cents(example.lowRatio)]).toEqual([1.1, 0.9]);
    expect([cents(example.premium), cents(example.discount)]).toEqual([0.1, 0.1]);
    expect([example.highResult, example.lowResult]).toEqual([-10, 10]);
    expect(example.highReturn).toBeCloseTo(-0.0909, 4);
    expect(example.lowReturn).toBeCloseTo(0.1111, 4);
  });
});

describe("taxa de administração", () => {
  const example = fundManagementFeeExample();

  it("cobra R$ 12,50 por mês sobre R$ 10.000", () => {
    expect([example.yearly, example.monthly]).toEqual([150, 12.5]);
    expect(example.pointsToMatch).toBeCloseTo(1.5);
  });

  it("leva R$ 158,71 no ano bom e R$ 139,85 no ano ruim", () => {
    expect([cents(example.good.fee), cents(example.good.end)]).toEqual([158.71, 11_033.23]);
    expect([cents(example.bad.fee), cents(example.bad.end)]).toEqual([139.85, 8_668.97]);
  });

  it("sem caixa, paga R$ 5, deve R$ 7,50 e sobram R$ 22,50 dos R$ 30 que entram", () => {
    expect([example.paid, example.owed, example.left]).toEqual([5, 7.5, 22.5]);
  });
});

describe("rendimento da gestora", () => {
  const example = fundIncomeExample();

  it("R$ 20.000 em 10.000 cotas dão R$ 2, e 95% deles pagam R$ 1,90", () => {
    expect([example.perQuota, cents(example.payout), example.top]).toEqual([2, 1.9, 102]);
    expect(cents(example.afterPayment)).toBe(FUND_INCOME.after[1]);
    expect(cents(example.before[0]!)).toBe(example.top);
  });

  it("no ano, R$ 6 de rendimento e a cota em R$ 108: retorno total de 14%", () => {
    expect([cents(example.totalReceived), example.end, example.priceGain]).toEqual([6, 108, 8]);
    expect(cents(example.totalGain)).toBe(14);
    expect(example.totalReturn).toBeCloseTo(0.14);
    expect([cents(example.incomeReturn), cents(example.priceReturn)]).toEqual([0.06, 0.08]);
  });
});

describe("fusão de gestoras", () => {
  const example = fundMergerExample();

  it("soma R$ 140.000 e troca cada cota por 0,32, com a cota que fica em R$ 125", () => {
    expect([example.goneWorth, example.keptWorth, example.total]).toEqual([40_000, 100_000, 140_000]);
    expect(example.swap).toBeCloseTo(0.32);
    expect([example.newQuotas, example.quotas, example.priceAfter]).toEqual([320, 1_120, 125]);
  });

  it("as suas 100 cotas viram 32 ou R$ 4.000, e 300 saídas pedem mais do que os R$ 9.000", () => {
    expect([example.yourWorth, example.yourQuotas]).toEqual([4_000, 32]);
    expect([example.exits, example.missing]).toEqual([12_000, 3_000]);
  });
});
