import { describe, expect, it } from "vitest";
import { crossovers } from "@/features/variable-income/lib/crossovers";
import {
  AVERAGE_PRICES,
  averageSignals,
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
  READING_PRICES,
  RETURNS,
  SHORT_PERIOD,
  sidewaysSignals,
  signalLag,
  simpleAverage,
  COMPOUND_TIMELINE,
  compoundYear,
  growth,
  RISK_RETURNS,
  diversifiedResult,
  realReturn,
  cdbPath,
  LIQUIDITY,
  markToMarketExample,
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

describe("como ler as médias móveis", () => {
  it("os 14 primeiros pregões são os do exemplo de médias móveis", () => {
    expect(READING_PRICES.slice(0, AVERAGE_PRICES.length)).toEqual([...AVERAGE_PRICES]);
  });

  it("tem 7 cruzamentos: a alta, a queda e 5 no mercado de lado, sempre alternando", () => {
    const signals = averageSignals();

    expect(signals.map(({ day, direction }) => [day, direction])).toEqual([
      [11, "up"],
      [16, "down"],
      [21, "up"],
      [22, "down"],
      [23, "up"],
      [24, "down"],
      [25, "up"],
    ]);
  });

  it("o sinal de alta vem no dia 11 com o preço 24% acima da mínima de R$ 25 do dia 8", () => {
    const { up } = signalLag();

    expect(up.low).toEqual({ price: 25, day: 8 });
    expect(up.signal.day).toBe(11);
    expect(up.signal.price).toBe(31);
    expect(up.rise).toBeCloseTo(0.24);
    expect(up.signal.short).toBeCloseTo(28.67, 2);
    expect(up.signal.long).toBeCloseTo(27.4, 2);
  });

  it("o sinal de baixa vem no dia 16 com o preço 15% abaixo do pico de R$ 33", () => {
    const { down } = signalLag();

    expect(down.peak).toEqual({ price: 33, day: 14 });
    expect(down.signal.day).toBe(16);
    expect(down.signal.price).toBe(28);
    expect(down.drop).toBeCloseTo(0.152, 3);
    expect(down.signal.short).toBeCloseTo(30.67, 2);
    expect(down.signal.long).toBeCloseTo(30.8, 2);
  });

  it("no mercado de lado são 5 cruzamentos e comprar no primeiro sinal de alta perde R$ 2 no dia seguinte", () => {
    const { signals, buyPrice, sellPrice, lossPerShare } = sidewaysSignals();

    expect(signals).toHaveLength(5);
    expect(buyPrice).toBe(26);
    expect(sellPrice).toBe(24);
    expect(lossPerShare).toBe(2);
    expect(signals[1]?.day).toBe((signals[0]?.day ?? 0) + 1);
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
    expect(findTopic("reading-averages").steps.join(" ")).toContain("R$ 28,67 contra R$ 27,40");
    expect(findTopic("reading-averages").steps.join(" ")).toContain("R$ 30,67 contra R$ 30,80");
    expect(findTopic("reading-averages").steps.join(" ")).toContain("24% acima");
    expect(findTopic("reading-averages").steps.join(" ")).toContain("15% abaixo do pico de R$ 33");
    expect(findTopic("reading-averages").steps.join(" ")).toContain("5 cruzamentos em 5 pregões");
    expect(findTopic("moving-averages").steps.join(" ")).not.toContain("cruza");
  });
});

describe("fundamentos de investir", () => {
  it("juros compostos: R$ 10.000 a 10% viram R$ 25.937 em 10 anos, com R$ 5.937 de juros sobre juros", () => {
    const end = compoundYear(10);
    expect(Math.round(end.total)).toBe(25_937);
    expect(end.simple).toBe(20_000);
    expect(Math.round(end.interestOnInterest)).toBe(5_937);
    expect(Math.round(compoundYear(2).interestOnInterest)).toBe(100);
  });

  it("juros compostos: a linha do tempo tem 4 passos, avança um ano por vez e termina no ano 10", () => {
    expect(new Set(COMPOUND_TIMELINE.map((beat) => beat.step))).toEqual(new Set([0, 1, 2, 3]));
    const years: number[] = COMPOUND_TIMELINE.map((beat) => beat.year);
    expect(years).toEqual([...years].sort((a, b) => a - b));
    years.forEach((year, index) => {
      if (index > 0) expect(year - (years[index - 1] ?? 0)).toBeLessThanOrEqual(1);
    });
    expect(years[0]).toBe(0);
    expect(years.at(-1)).toBe(10);
    expect(findTopic("compound-interest").steps.join(" ")).toContain("R$ 5.937");
  });

  it("risco e retorno: o B passa à frente, cai abaixo do A no terceiro ano e termina na frente", () => {
    const steady = growth(RISK_RETURNS.steady).map(Math.round);
    const bumpy = growth(RISK_RETURNS.bumpy).map(Math.round);
    expect([steady[2], bumpy[2]]).toEqual([12_100, 16_900]);
    expect([steady[3], bumpy[3]]).toEqual([13_310, 11_830]);
    expect([steady.at(-1), bumpy.at(-1)]).toEqual([16_105, 17_035]);
  });

  it("diversificação: R$ 6.000 numa ação só contra R$ 9.600 em cinco", () => {
    const { concentrated, spread, parts } = diversifiedResult();
    expect(concentrated).toBe(6_000);
    expect(Math.round(spread)).toBe(9_600);
    expect(parts.map(Math.round)).toEqual([1_200, 1_800, 2_100, 2_200, 2_300]);
  });

  it("retorno real: 5% com inflação de 6% é −0,94%, e 8% é +1,89%", () => {
    expect(realReturn(0.05, 0.06)).toBeCloseTo(-0.0094, 4);
    expect(realReturn(0.08, 0.06)).toBeCloseTo(0.0189, 4);
  });

  it("liquidez: em 2 anos o CDB de prazo chega a R$ 12.432 e o de liquidez diária a R$ 12.100", () => {
    expect(Math.round(cdbPath(LIQUIDITY.locked).at(-1) ?? 0)).toBe(12_432);
    expect(Math.round(cdbPath(LIQUIDITY.daily).at(-1) ?? 0)).toBe(12_100);
  });

  it("marcação a mercado: curva R$ 24.998,48, mercado R$ 23.879,32 e vencimento R$ 34.933,25 no mesmo prazo", () => {
    const { today, maturity, markdown, curve, market } = markToMarketExample();
    expect(today.curve.toFixed(2)).toBe("24998.48");
    expect(today.market.toFixed(2)).toBe("23879.32");
    expect(maturity.toFixed(2)).toBe("34933.25");
    expect(markdown.toFixed(2)).toBe("-1119.16");
    expect(market.at(-1)).toBeCloseTo(curve.at(-1) ?? 0, 6);
  });
});
