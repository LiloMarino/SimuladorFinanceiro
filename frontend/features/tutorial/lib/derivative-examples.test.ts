import { describe, expect, it } from "vitest";
import {
  callResult,
  coveredResult,
  FUTURE_CLOSES,
  FUTURE_DAILY,
  FUTURE_EXAMPLE,
  FUTURE_GUARANTEE,
  FUTURE_VALUE,
  futurePoints,
  futureResult,
  HEDGE_EXAMPLE,
  HEDGE_HISTORY,
  HEDGE_PATHS,
  hedgeOutcome,
  nakedResult,
  OPTION_EXAMPLE,
  OPTION_PATHS,
  putResult,
  WRITE_EXAMPLE,
  WRITE_PATHS,
} from "./derivative-examples";
import { topicList } from "./topics";

const last = (path: readonly number[]) => path.at(-1)!;
const stepsOf = (id: string) => topicList.find((topic) => topic.id === id)!.steps.join(" ");

describe("opções: call e put", () => {
  it("a call ganha R$ 320 a R$ 31 e perde os R$ 80 do prêmio a R$ 26", () => {
    expect(callResult(last(OPTION_PATHS.above))).toBeCloseTo(320);
    expect(callResult(last(OPTION_PATHS.between))).toBeCloseTo(-80);
  });

  it("no final do meio, a ação fica entre os dois preços combinados do começo ao fim", () => {
    expect(Math.max(...OPTION_PATHS.between)).toBeLessThan(OPTION_EXAMPLE.call.strike);
    expect(Math.min(...OPTION_PATHS.between)).toBeGreaterThan(OPTION_EXAMPLE.put.strike);
  });

  it("a put ganha R$ 440 a R$ 18, e no meio as duas perdem só o prêmio", () => {
    expect(putResult(last(OPTION_PATHS.below))).toBeCloseTo(440);
    expect(callResult(25)).toBeCloseTo(-80);
    expect(putResult(25)).toBeCloseTo(-60);
  });

  it("o texto cita os mesmos resultados da cena", () => {
    for (const cited of ["**+R$ 320**", "**R$ 80**", "**+R$ 440**"]) expect(stepsOf("call-put")).toContain(cited);
  });
});

describe("proteger as ações com uma put", () => {
  const { price, strike } = HEDGE_EXAMPLE;

  it.each([
    ["cai a R$ 30", last(HEDGE_PATHS.fall), { without: -1_000, paid: 800, kept: -200, withPut: -300 }],
    ["termina no preço combinado", strike, { without: -200, paid: 0, kept: -200, withPut: -300 }],
    ["termina onde começou", price, { without: 0, paid: 0, kept: 0, withPut: -100 }],
    ["sobe a R$ 46", last(HEDGE_PATHS.rise), { without: 600, paid: 0, kept: 600, withPut: 500 }],
  ])("quando a ação %s", (_, end, expected) => {
    expect(hedgeOutcome(end)).toEqual({ cost: 100, ...expected });
  });

  it.each([38, 30, 10, 0])("com a ação a R$ %i, a perda com a put é sempre de R$ 300", (end) => {
    expect(hedgeOutcome(end).withPut).toBe(-300);
  });

  it("os dois finais saem de hoje e chegam juntos ao vencimento", () => {
    expect(last(HEDGE_HISTORY)).toBe(price);
    expect(HEDGE_PATHS.fall).toHaveLength(HEDGE_PATHS.rise.length);
  });

  it("o texto cita os mesmos resultados da cena", () => {
    for (const cited of ["R$ 1.000", "R$ 200", "R$ 300", "R$ 600", "R$ 500", "R$ 100"]) {
      expect(stepsOf("protective-put")).toContain(cited);
    }
  });
});

describe("vender opções", () => {
  it("coberta, ganha R$ 250 a R$ 41,50 e para em R$ 300 a partir do preço combinado", () => {
    expect(coveredResult(last(WRITE_PATHS.calm))).toBeCloseTo(250);
    for (const price of [WRITE_EXAMPLE.strike, last(WRITE_PATHS.rise), last(WRITE_PATHS.surge)]) {
      expect(coveredResult(price)).toBe(300);
    }
  });

  it("descoberta, perde R$ 500 a R$ 48 e R$ 1.700 a R$ 60, e nunca ganha mais que o prêmio", () => {
    expect(nakedResult(last(WRITE_PATHS.rise))).toBe(-500);
    expect(nakedResult(last(WRITE_PATHS.surge))).toBe(-1_700);
    expect(nakedResult(20)).toBe(100);
  });
});

describe("futuro: o acerto de cada dia", () => {
  it("o contrato vale R$ 26.000 e prende R$ 3.900 de garantia", () => {
    expect(FUTURE_VALUE).toBe(26_000);
    expect(FUTURE_GUARANTEE).toBe(3_900);
    expect(FUTURE_EXAMPLE.cash - FUTURE_GUARANTEE).toBe(3_600);
  });

  it("os três dias somam −R$ 260, e o último fechamento bate com a soma dos pontos", () => {
    expect(FUTURE_DAILY).toEqual([200, -300, -160]);
    expect(FUTURE_CLOSES).toEqual([130_000, 131_000, 129_500, 128_700]);
    const points = FUTURE_CLOSES.at(-1)! - FUTURE_CLOSES[0]!;
    expect(points * FUTURE_EXAMPLE.pointValue).toBeCloseTo(-260);
  });

  it("6% do índice são 7.800 pontos, R$ 1.560 e 40% da garantia", () => {
    expect(futurePoints(FUTURE_EXAMPLE.bet)).toBe(7_800);
    expect(futureResult(FUTURE_EXAMPLE.bet)).toBeCloseTo(1_560);
    expect(futureResult(FUTURE_EXAMPLE.bet) / FUTURE_GUARANTEE).toBeCloseTo(0.4);
  });

  it("um contrato vendido devolve o que R$ 26.000 em ações perdem com o índice", () => {
    expect(futureResult(FUTURE_EXAMPLE.hedge)).toBeCloseTo(FUTURE_VALUE * FUTURE_EXAMPLE.hedge);
  });
});
