import { describe, expect, it } from "vitest";
import { crossovers } from "@/features/variable-income/lib/crossovers";
import {
  AVERAGE_PRICES,
  callPrice,
  gradeFor,
  leftAfterSale,
  leverageExample,
  LONG_PERIOD,
  ORDER_BOOK_EXAMPLE,
  orderTypesExample,
  ownShare,
  pearson,
  ratingExample,
  RETURNS,
  SHORT_PERIOD,
  simpleAverage,
} from "./concept-examples";
import { findTopic } from "./topics";

const points = (values: (number | null)[]) =>
  values.flatMap((value, index) => (value === null ? [] : [{ date: String(index), value }]));

describe("alavancagem", () => {
  it("vai de 100% a 125% quando a ação cai 10%", () => {
    const { before, after, loss, lossOfOwn } = leverageExample();

    expect(before.leverage).toBe(1);
    expect(after.leverage).toBeCloseTo(1.25);
    expect(after.equity).toBe(8_000);
    expect(loss).toBe(2_000);
    expect(lossOfOwn).toBeCloseTo(0.2);
  });
});

describe("corte de perdas forçado", () => {
  it("a parte do jogador cai de 50% a 28,6% e a chamada vem em R$ 28,57", () => {
    expect(ownShare(40)).toBeCloseTo(0.5);
    expect(ownShare(31)).toBeCloseTo(0.355, 3);
    expect(ownShare(28)).toBeCloseTo(0.286, 3);
    expect(callPrice()).toBeCloseTo(28.57, 2);
    expect(ownShare(callPrice())).toBeCloseTo(0.3);
  });

  it("vendida na abertura a R$ 27, sobram R$ 700 dos R$ 2.000", () => {
    expect(leftAfterSale(27)).toBe(700);
  });
});

describe("médias móveis", () => {
  it("só existem com a janela completa", () => {
    const short = simpleAverage(AVERAGE_PRICES, SHORT_PERIOD);

    expect(short.slice(0, 2)).toEqual([null, null]);
    expect(short[2]).toBeCloseTo(89 / 3);
    expect(simpleAverage(AVERAGE_PRICES, LONG_PERIOD)[3]).toBeNull();
  });

  it("a média curta cruza a longa para cima no dia 11, uma única vez", () => {
    const found = crossovers(
      points(simpleAverage(AVERAGE_PRICES, SHORT_PERIOD)),
      points(simpleAverage(AVERAGE_PRICES, LONG_PERIOD)),
    );

    expect(found).toEqual([{ date: "10", direction: "up" }]);
  });
});

describe("nota de risco", () => {
  it("soma 30 + 18 + 30 = 78, a nota A", () => {
    const example = ratingExample();

    expect(example.points).toEqual({ leverage: 30, volatility: 18, payments: 30 });
    expect(example.total).toBe(78);
    expect(gradeFor(example.total)).toBe("A");
  });

  it.each([
    [0, "D"],
    [29, "D"],
    [30, "CCC"],
    [69, "BBB"],
    [70, "A"],
    [90, "AAA"],
    [100, "AAA"],
  ])("%i pontos é a nota %s", (total, grade) => {
    expect(gradeFor(total)).toBe(grade);
  });
});

describe("correlação", () => {
  it("o exemplo dá perto de +1, perto de 0 e perto de −1", () => {
    expect(pearson(RETURNS.a, RETURNS.together)).toBeCloseTo(0.97, 2);
    expect(pearson(RETURNS.a, RETURNS.unrelated)).toBeCloseTo(0.01, 2);
    expect(pearson(RETURNS.a, RETURNS.opposite)).toBeCloseTo(-0.95, 2);
  });
});

describe("ordem a mercado e limitada", () => {
  it("a mercado leva a melhor venda e parte da seguinte: preço médio de R$ 12,36 e total de R$ 4.944", () => {
    const { market } = orderTypesExample();

    expect(market.fills).toEqual([
      { price: 12.35, size: 200 },
      { price: 12.37, size: 200 },
    ]);
    expect(market.average).toBeCloseTo(12.36, 4);
    expect(market.total).toBeCloseTo(4944, 4);
  });

  it("a limitada a R$ 12,30 custa R$ 24 a menos, se executar", () => {
    const { limitTotal, saving } = orderTypesExample();

    expect(limitTotal).toBeCloseTo(4920, 4);
    expect(saving).toBeCloseTo(24, 4);
  });

  it("a ordem limitada espera abaixo da melhor compra e a melhor venda está acima dela", () => {
    const { buys, sells, limitPrice } = ORDER_BOOK_EXAMPLE;

    expect(limitPrice).toBeLessThan(buys[0].price);
    expect(sells[0].price).toBeGreaterThan(buys[0].price);
  });
});

describe("texto dos passos", () => {
  it("cita os números calculados do exemplo", () => {
    expect(findTopic("forced-loss-cut").steps.join(" ")).toContain("R$ 28,57");
    expect(findTopic("risk-rating").steps.join(" ")).toContain("78 pontos");
    expect(findTopic("correlation").steps.join(" ")).toContain("+0,97");
    expect(findTopic("correlation").steps.join(" ")).toContain("−0,95");
    expect(findTopic("order-types").steps.join(" ")).toContain("R$ 12,36");
    expect(findTopic("order-types").steps.join(" ")).toContain("R$ 24");
    expect(findTopic("moving-averages").steps.join(" ")).toContain("R$ 28,67 contra R$ 27,40");
  });
});
