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
  HEDGE_PATHS,
  hedgedResult,
  nakedResult,
  OPTION_EXAMPLE,
  OPTION_PATHS,
  putResult,
  sharesResult,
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

  it("a ação passa do preço da call no caminho e termina abaixo dele", () => {
    expect(Math.max(...OPTION_PATHS.between)).toBeGreaterThan(OPTION_EXAMPLE.call.strike);
    expect(last(OPTION_PATHS.between)).toBeLessThan(OPTION_EXAMPLE.call.strike);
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
  it("na queda a R$ 30, a perda de R$ 1.000 vira R$ 300; na alta a R$ 46, o ganho de R$ 600 vira R$ 500", () => {
    expect(sharesResult(last(HEDGE_PATHS.fall))).toBe(-1_000);
    expect(hedgedResult(last(HEDGE_PATHS.fall))).toBe(-300);
    expect(sharesResult(last(HEDGE_PATHS.rise))).toBe(600);
    expect(hedgedResult(last(HEDGE_PATHS.rise))).toBe(500);
  });

  it.each([38, 30, 10, 0])("com a ação a R$ %i, a perda com a put é sempre de R$ 300", (price) => {
    expect(hedgedResult(price)).toBe(-300);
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
