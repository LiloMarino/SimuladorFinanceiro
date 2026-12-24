import { describe, expect, it } from "vitest";
import {
  ATR_CANDLES,
  atrReading,
  averagesReading,
  BANDS,
  bollingerReading,
  CANDLES,
  CLOSES,
  fallingBefore,
  HAMMER_CANDLES,
  HAMMER_DAY,
  HAMMER_MISS_CANDLES,
  hammerShape,
  MACD,
  macdReading,
  obvReading,
  OBV,
  PHASES,
  RSI,
  comparisonReading,
  rsiReading,
  stochasticReading,
  SWINGS,
  WAVE_CANDLES,
  WAVE_CLOSES,
  wholeNote,
  SPIKE_DAY,
  STOCHASTIC,
  summaryReading,
  summaryScore,
} from "./indicator-examples";
import type { Trade } from "./signal-trades";
import { findTopic, type Topic } from "./topics";

// Os números conferidos contra as funções do servidor (indicators.py e summary.py) com o mesmo histórico

describe("o histórico do exemplo", () => {
  it("tem 70 pregões, a mínima de R$ 24,30 no dia 30 e a máxima de R$ 38,50 no dia 55", () => {
    expect(CLOSES).toHaveLength(70);
    expect(Math.min(...CLOSES)).toBe(CLOSES[PHASES.bottom]);
    expect(CLOSES[PHASES.bottom]).toBe(24.3);
    expect(Math.max(...CLOSES)).toBe(CLOSES[PHASES.top]);
    expect(CLOSES[PHASES.top]).toBe(38.5);
  });

  it("abre no fechamento anterior, com R$ 0,30 de sombra dos dois lados", () => {
    expect(CANDLES[1]).toEqual({ open: 30, close: 30.4, high: 30.7, low: 29.7, volume: 12 });
    expect(CANDLES[SPIKE_DAY]?.volume).toBe(40);
  });
});

/** Os pregões de `from` a `to`, contados de 1, em que o teste vale. */
const days = (from: number, to: number, test: (day: number) => boolean) =>
  Array.from({ length: to - from + 1 }, (_, i) => from + i).filter(test);

describe("IFR", () => {
  it("bate com o servidor", () => {
    expect(RSI[13]).toBeNull();
    expect(RSI[14]).toBeCloseTo(74.7, 1);
    expect(RSI[29]).toBeCloseTo(22.2, 1);
    expect(RSI[49]).toBeCloseTo(83.7, 1);
  });

  it("fica abaixo de 30 do dia 27 ao 31 e acima de 70 do dia 43 ao 55", () => {
    const below = days(21, 42, (day) => (RSI[day - 1] ?? 50) < 30);
    const above = days(41, 55, (day) => (RSI[day - 1] ?? 50) > 70);

    expect(below).toEqual([27, 28, 29, 30, 31]);
    expect(above).toEqual([43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55]);
    expect(CLOSES[PHASES.top]! / CLOSES[42]! - 1).toBeCloseTo(0.246, 3);
  });
});

describe("Bandas de Bollinger", () => {
  const { middle, upper, lower, under, over, hit, miss } = bollingerReading();
  const band = (day: number) => [lower[day - 1], upper[day - 1]].map((value) => +value!.toFixed(2));

  it("bate com o servidor", () => {
    expect(BANDS.lower[19]).toBeCloseTo(29.68, 2);
    expect(BANDS.upper[19]).toBeCloseTo(30.64, 2);
    expect(BANDS.lower[27]).toBeCloseTo(25.5, 2);
  });

  it("no dia 20 a média é R$ 30,12, o afastamento típico R$ 0,16 e a faixa vai de 29,79 a 30,45", () => {
    expect(middle[19]).toBeCloseTo(30.12, 2);
    expect((upper[19]! - middle[19]!) / 2).toBeCloseTo(0.163, 3);
    expect(band(20)).toEqual([29.79, 30.45]);
  });

  it("tem a faixa dos dias das operações", () => {
    expect([21, 31, 43, 67].map((day) => WAVE_CLOSES[day - 1])).toEqual([29.5, 31.6, 27.8, 25.4]);
    expect(lower[20]).toBeCloseTo(29.67, 2);
    expect(upper[30]).toBeCloseTo(31.31, 2);
    expect(lower[42]).toBeCloseTo(28.17, 2);
    expect(upper[66]).toBeCloseTo(25.06, 2);
  });

  it("o preço fica colado embaixo do dia 43 ao 48 e em cima do 67 ao 75", () => {
    expect(days(36, 60, under)).toEqual([43, 44, 45, 46, 47, 48]);
    expect(days(60, 75, over)).toEqual([67, 68, 69, 70, 71, 72, 73, 74, 75]);
  });

  it("indo e voltando ganha 7,1%, e com direção perde 8,6%", () => {
    expect(operations(hit.trades)).toEqual([[21, 29.5, 31, 31.6]]);
    expect(operations(miss.trades)).toEqual([[43, 27.8, 67, 25.4]]);
    expect([...percents(hit.trades), ...percents(miss.trades)]).toEqual([7.1, -8.6]);
    expect([hit.money, miss.money].map(Math.round)).toEqual([1071, 914]);
  });

  it("o texto dos passos cita os números do exemplo", () => {
    for (const cited of ["+7,1%", "8,6%", "R$ 1.071", "R$ 914"]) {
      expect(steps("bollinger-bands")).toContain(cited);
    }
  });
});

describe("MACD", () => {
  it("bate com o servidor e nasce com 34 pregões", () => {
    expect(MACD.line[25]).toBeCloseTo(-1.149, 3);
    expect(MACD.signal[32]).toBeNull();
    expect(MACD.signal[33]).toBeCloseTo(-1.505, 3);
    expect(MACD.line[49]).toBeCloseTo(1.795, 3);
  });
});

describe("Estocástico", () => {
  it("bate com o servidor", () => {
    expect(STOCHASTIC.k[13]).toBeCloseTo(50, 1);
    expect(STOCHASTIC.k[29]).toBeCloseTo(4.5, 1);
    expect(STOCHASTIC.d[15]).toBeCloseTo(64.3, 1);
    expect(STOCHASTIC.k[65]).toBeCloseTo(14.3, 1);
  });
});

describe("ATR", () => {
  const { atr, tightStop, wideStop, lateStop, tight, wide, gap } = atrReading();

  it("anda R$ 1,00 por dia nos 14 primeiros pregões e R$ 0,55 depois dos dias calmos", () => {
    expect(ATR_CANDLES).toHaveLength(49);
    for (const candle of ATR_CANDLES.slice(0, 14)) expect(candle.high - candle.low).toBeCloseTo(1);
    expect(atr[12]).toBeNull();
    expect(atr[13]).toBeCloseTo(1, 6);
    expect(atr[45]).toBeCloseTo(0.55, 2);
  });

  it("a proteção de 50 centavos vende no dia 16, e a de 2 ATR aguenta até o dia 46", () => {
    expect([tightStop, wideStop]).toEqual([29.5, 28]);
    expect(operations(tight.trades)).toEqual([[14, 30, 16, 29.5]]);
    expect(Math.min(...ATR_CANDLES.slice(14, 46).map((candle) => candle.low))).toBeGreaterThan(wideStop);
    expect(operations(wide.trades)).toEqual([[14, 30, 32, 34]]);
  });

  it("na abertura em salto do dia 47, a venda sai no preço da abertura", () => {
    expect(lateStop).toBe(33.3);
    expect(ATR_CANDLES[46]?.high).toBeLessThan(lateStop);
    expect(operations(gap.trades)).toEqual([[46, 34.4, 47, 30.5]]);
  });

  it("o texto dos passos cita os números do exemplo", () => {
    expect([...percents(tight.trades), ...percents(wide.trades), ...percents(gap.trades)]).toEqual([-1.7, 13.3, -11.3]);
    expect([tight.money, wide.money, gap.money].map(Math.round)).toEqual([983, 1133, 887]);
    for (const cited of ["R$ 1,00", "−1,7%", "2 ATR", "13,3%", "−11,3%"]) {
      expect(steps("atr")).toContain(cited);
    }
  });
});

describe("OBV", () => {
  it("bate com o servidor, em milhões de ações", () => {
    expect(OBV[0]).toBe(0);
    expect(OBV[29]).toBeCloseTo(-72, 1);
    expect(OBV[54]).toBeCloseTo(273, 1);
    expect(OBV[69]).toBeCloseTo(313, 1);
  });
});

describe("Resumo técnico", () => {
  it("no dia 50 dá 4 compras e 2 vendas: Compra", () => {
    const { buys, sells, counted, score } = summaryScore(49);

    expect([buys, sells, counted]).toEqual([4, 2, 7]);
    expect(score).toBeCloseTo(0.2857, 4);
  });

  const { early, bottom, exit, call, top, gained, missed } = summaryReading();
  const tally = (day: number) => {
    const { buys, sells, counted, score } = summaryScore(day - 1);
    return [buys, sells, counted, score];
  };

  it("tem as três notas da cena: 50% no dia 37, 20% no 27 e −40% no 32", () => {
    expect([call, early, exit].map(({ day, price }) => [day, price])).toEqual([
      [37, 27.5],
      [27, 25.5],
      [32, 25.6],
    ]);
    expect(tally(call.day)).toEqual([3, 0, 6, 0.5]);
    expect(tally(early.day)).toEqual([3, 2, 5, 0.2]);
    expect(tally(exit.day)).toEqual([0, 2, 5, -0.4]);
    expect([bottom.day, bottom.price, top.day, top.price]).toEqual([30, 24.3, 55, 38.5]);
  });

  it("da Compra forte ao topo dá +40,0%, e quem saiu na Venda ficou fora de +50,4%", () => {
    expect([...percents(gained.trades), ...percents(missed.trades)]).toEqual([40, 50.4]);
    expect(Math.round(gained.money)).toBe(1400);
    expect(Math.round(missed.money - 1000)).toBe(504);
  });

  it("o texto dos passos cita os números do exemplo", () => {
    for (const cited of ["(3 − 0) ÷ 6 = **50%**", "R$ 27,50 a R$ 38,50", "+40,0%", "dia 27", "dia 32"]) {
      expect(steps("technical-summary")).toContain(cited);
    }
  });

  it("no fundo, no dia 30, dá empate: 2 compras e 2 vendas, com a MME 50 e o MACD ainda sem valor", () => {
    const { buys, sells, counted, score, votes } = summaryScore(29);

    expect([buys, sells, counted, score]).toEqual([2, 2, 5, 0]);
    expect(votes.filter((vote) => vote.vote === null).map((vote) => vote.name)).toEqual(["MME 50", "MACD"]);
  });
});

describe("martelo", () => {
  it("tem corpo pequeno no alto e sombra de baixo de pelo menos 2 corpos", () => {
    const { body, range, upper, lower } = hammerShape();

    expect(body).toBeCloseTo(0.4);
    expect(body).toBeGreaterThan(0.1 * range);
    expect(lower).toBeGreaterThanOrEqual(2 * body);
    expect(upper).toBeLessThanOrEqual(body);
  });

  it("vem depois de uma queda e o preço sobe 10,4% nos 5 pregões seguintes", () => {
    expect(fallingBefore().falling).toBe(true);
    const close = HAMMER_CANDLES[HAMMER_DAY]?.close ?? 0;
    const after = HAMMER_CANDLES[HAMMER_DAY + 5]?.close ?? 0;

    expect(after / close - 1).toBeCloseTo(0.104, 3);
  });

  it("o martelo que erra passa no mesmo teste, vem de uma queda e perde 7,0% nos 5 pregões seguintes", () => {
    const hammer = HAMMER_MISS_CANDLES[HAMMER_DAY]!;
    const { body, range, upper, lower } = hammerShape(hammer);

    expect(body).toBeGreaterThan(0.1 * range);
    expect(lower).toBeGreaterThanOrEqual(2 * body);
    expect(upper).toBeLessThanOrEqual(body);
    expect(fallingBefore(HAMMER_DAY, HAMMER_MISS_CANDLES).falling).toBe(true);
    expect(HAMMER_MISS_CANDLES).toHaveLength(HAMMER_CANDLES.length);
    expect(HAMMER_MISS_CANDLES[HAMMER_DAY + 5]!.close / hammer.close - 1).toBeCloseTo(-0.07, 3);
  });
});

describe("como ler as médias móveis", () => {
  const { closes, short, long, trend, side } = averagesReading();
  const day = (values: readonly (number | null)[], number: number) => values[number - 1];

  it("usa 51 pregões, do 20º em diante", () => {
    expect(closes).toHaveLength(51);
    expect(closes.slice(0, 3)).toEqual([30, 29.4, 28.9]);
  });

  it("tem as médias dos dias 11 a 13 e 39 que a cena mostra", () => {
    expect(day(short, 11)).toBeCloseTo(24.63, 2);
    expect(day(long, 11)).toBeCloseTo(25.12, 2);
    expect(day(short, 12)).toBeCloseTo(24.6, 2);
    expect(day(long, 12)).toBeCloseTo(24.86, 2);
    expect(day(short, 13)).toBeCloseTo(24.93, 2);
    expect(day(long, 13)).toBeCloseTo(24.88, 2);
    expect(day(short, 39)).toBeCloseTo(37.77, 2);
    expect(day(long, 39)).toBeCloseTo(37.98, 2);
  });

  it("com direção, compra a R$ 25,60 no dia 13 e vende a R$ 37,40 no dia 39: +46,1%", () => {
    expect(trend.trades.map(({ buy, sell }) => [buy.day, buy.price, sell.day, sell.price])).toEqual([
      [13, 25.6, 39, 37.4],
    ]);
    expect(trend.change).toBeCloseTo(0.461, 3);
    expect(Math.round(trend.money)).toBe(1_461);
  });

  it("de lado, são cinco compras e cinco vendas com perda, somando −10,8%", () => {
    expect(side.trades.map(({ buy, sell }) => [buy.day, buy.price, sell.day, sell.price])).toEqual([
      [42, 38.1, 43, 37.2],
      [44, 38, 45, 37.1],
      [46, 37.9, 47, 37],
      [48, 37.8, 49, 36.9],
      [50, 37.7, 51, 37],
    ]);
    [-0.024, -0.024, -0.024, -0.024, -0.019].forEach((change, index) => {
      expect(side.trades[index]?.change).toBeCloseTo(change, 3);
    });
    expect(side.change).toBeCloseTo(-0.108, 3);
    expect(Math.round(side.money)).toBe(892);
  });

  it("o texto dos passos cita os números do exemplo", () => {
    const steps = findTopic("moving-averages").steps.join(" ");

    expect(steps).toContain("no dia 13, a R$ 25,60");
    expect(steps).toContain("No dia 39, a R$ 37,40: **+46,1%**");
    expect(steps).toContain("5 compras, 5 vendas e **−10,8%**");
  });
});

const operations = (trades: readonly Trade[]) =>
  trades.map(({ buy, sell }) => [buy.day, buy.price, sell.day, sell.price]);

const percents = (trades: readonly Trade[]) => trades.map(({ change }) => +(change * 100).toFixed(1));

const steps = (topic: Topic["id"]) => {
  const found = findTopic(topic);
  return "steps" in found ? found.steps.join(" ") : "";
};

describe("como ler o OBV", () => {
  const { candles, closes, balance, trend, side } = obvReading();

  it("tem o saldo dos dias que a cena mostra", () => {
    expect(closes).toHaveLength(candles.length);
    expect([1, 6, 27, 32, 35, 40].map((day) => Math.round(balance[day - 1]!))).toEqual([0, 18, 336, 333, 376, 373]);
    expect(candles[34]?.volume).toBe(40);
  });

  it("com direção, compra no dia 6 e vende no dia 32: +42,4%", () => {
    expect(operations(trend.trades)).toEqual([[6, 26.2, 32, 37.3]]);
    expect(percents(trend.trades)).toEqual([42.4]);
    expect(Math.round(trend.money)).toBe(1424);
  });

  it("de lado, são três compras com perda, somando −6,9%", () => {
    expect(operations(side.trades)).toEqual([
      [33, 38.1, 34, 37.2],
      [35, 38, 40, 36.9],
      [41, 37.7, 42, 37],
    ]);
    expect(percents(side.trades)).toEqual([-2.4, -2.9, -1.9]);
    expect(Math.round(side.money)).toBe(931);
  });

  it("o texto dos passos cita os números do exemplo", () => {
    for (const cited of ["+42,4%", "−2,4%", "40 milhões", "5 pregões", "−2,9%", "R$ 1.424", "R$ 931"]) {
      expect(steps("obv")).toContain(cited);
    }
  });
});

describe("como ler o MACD", () => {
  const { closes, line, signal, histogram, trend, side } = macdReading();

  it("tem 65 pregões, a distância do dia 5 e a barra que passa de zero no dia 10", () => {
    expect(closes).toHaveLength(65);
    expect(line[4]).toBeCloseTo(-1.31, 2);
    expect(line[9]).toBeCloseTo(-1.04, 2);
    expect(signal[9]).toBeCloseTo(-1.11, 2);
    expect(histogram[9]).toBeCloseTo(0.07, 2);
    expect(histogram.slice(0, 9).every((bar) => bar! < 0)).toBe(true);
    expect(histogram.slice(9, 29).every((bar) => bar! > 0)).toBe(true);
    expect(histogram[29]).toBeLessThan(0);
  });

  it("com direção, compra no dia 10 e vende no dia 30, depois do topo: +18,6%", () => {
    expect(operations(trend.trades)).toEqual([[10, 26.9, 30, 31.9]]);
    expect(Math.max(...closes.slice(0, 30))).toBe(33.6);
    expect(closes.indexOf(33.6) + 1).toBe(27);
    expect(percents(trend.trades)).toEqual([18.6]);
    expect(Math.round(trend.money)).toBe(1186);
  });

  it("de lado, são três compras e três perdas, somando −10,8%", () => {
    expect(operations(side.trades)).toEqual([
      [33, 33.9, 36, 32.9],
      [53, 33.7, 54, 32.9],
      [61, 34.1, 64, 32.1],
    ]);
    expect(percents(side.trades)).toEqual([-2.9, -2.4, -5.9]);
    expect(side.change).toBeCloseTo(-0.108, 3);
    expect(Math.round(side.money)).toBe(892);
  });

  it("o texto dos passos cita os números do exemplo", () => {
    for (const cited of ["no dia 10", "no dia 30: **+18,6%**", "R$ 1.186", "R$ 892"]) {
      expect(steps("macd")).toContain(cited);
    }
  });
});

describe("como ler o IFR", () => {
  const { rsi, calc, rule, hold } = rsiReading();

  it("no dia 30, a média das altas é R$ 0,10 e a das quedas R$ 0,34: IFR 22", () => {
    expect(calc.day).toBe(30);
    expect(calc.gain).toBeCloseTo(0.1, 2);
    expect(calc.loss).toBeCloseTo(0.34, 2);
    expect(Math.round(rsi[29]!)).toBe(22);
  });

  it("indo e voltando, o passo pequeno e o grande ficam perto de 50", () => {
    expect(SWINGS.map((swing) => swing.step)).toEqual([0.2, 1]);
    for (const { rsi: value, closes } of SWINGS) {
      expect(closes).toHaveLength(14);
      expect(value).toBeGreaterThan(45);
      expect(value).toBeLessThan(55);
    }
  });

  it("compra no dia 27 e vende no dia 43: +21,2%", () => {
    expect(operations(rule.trades)).toEqual([[27, 25.5, 43, 30.9]]);
    expect([rsi[26], rsi[42]].map((value) => Math.round(value!))).toEqual([27, 71]);
    expect(percents(rule.trades)).toEqual([21.2]);
    expect(Math.round(rule.money)).toBe(1212);
  });

  it("fica acima de 70 do dia 43 ao 59, e quem segurou até o dia 55 fez +51,0%", () => {
    expect(rsi.slice(42, 59).every((value) => value! > 70)).toBe(true);
    expect(rsi[41]).toBeLessThanOrEqual(70);
    expect(rsi[59]).toBeLessThanOrEqual(70);
    expect(operations(hold.trades)).toEqual([[27, 25.5, 55, 38.5]]);
    expect(percents(hold.trades)).toEqual([51]);
    expect(Math.round(hold.money)).toBe(1510);
    expect((38.5 / 30.9 - 1) * 100).toBeCloseTo(24.6, 1);
  });

  it("o texto dos passos cita os números do exemplo", () => {
    for (const cited of ["IFR **22**", "R$ 25,50", "R$ 30,90: **+21,2%**", "**24,6%**", "R$ 1.212", "R$ 1.510"]) {
      expect(steps("rsi")).toContain(cited);
    }
  });
});

describe("como ler o estocástico", () => {
  const { k, hit, miss } = stochasticReading();

  it("no dia 22, o fechamento de R$ 29,00 está a 15% da faixa de R$ 28,70 a R$ 30,70", () => {
    const window = WAVE_CANDLES.slice(8, 22);
    expect(Math.min(...window.map((candle) => candle.low))).toBe(28.7);
    expect(Math.max(...window.map((candle) => candle.high))).toBe(30.7);
    expect(WAVE_CLOSES[21]).toBe(29);
    expect(Math.round(k[21]!)).toBe(15);
  });

  it("de ida e volta, compra no dia 22 e vende no dia 29: +5,2%", () => {
    expect(operations(hit.trades)).toEqual([[22, 29, 29, 30.5]]);
    expect(wholeNote(k[28]!)).toBe(88);
    expect(percents(hit.trades)).toEqual([5.2]);
    expect(Math.round(hit.money)).toBe(1052);
  });

  it("na queda, o %K fica abaixo de 20 do dia 40 ao 58 e a compra perde 14,8%", () => {
    expect(k.slice(39, 58).every((value) => value! < 20)).toBe(true);
    expect(k[58]).toBeGreaterThanOrEqual(20);
    expect(operations(miss.trades)).toEqual([[40, 29.8, 67, 25.4]]);
    expect([k[39], k[66]].map((value) => Math.round(value!))).toEqual([12, 83]);
    expect(Math.min(...WAVE_CLOSES)).toBe(24.1);
    expect(percents(miss.trades)).toEqual([-14.8]);
    expect(Math.round(miss.money)).toBe(852);
  });

  it("o texto dos passos cita os números do exemplo", () => {
    for (const cited of ["**15%**", "**+5,2%**", "**14,8%**", "R$ 1.052", "R$ 852"]) {
      expect(steps("stochastic")).toContain(cited);
    }
  });
});

describe("IFR ou estocástico", () => {
  const { k, rsi, position, strength } = comparisonReading();

  it("de lado, o %K vai de 14 a 52 e volta, e o IFR fica perto de 60", () => {
    expect([66, 67, 68].map((day) => CLOSES[day - 1])).toEqual([37, 37.8, 36.9]);
    expect([66, 67, 68].map((day) => Math.round(k[day - 1]!))).toEqual([14, 52, 14]);
    expect([66, 67, 68].map((day) => Math.round(rsi[day - 1]!))).toEqual([59, 62, 56]);
  });

  it("o estocástico compra 6 pregões antes, e o preço ainda cai 13% até a compra do IFR", () => {
    expect(operations(position.trades)).toEqual([[21, 29.4, 38, 28.1]]);
    expect(percents(position.trades)).toEqual([-4.4]);
    expect(operations(strength.trades)).toEqual([[27, 25.5, 43, 30.9]]);
    expect(Math.round((1 - 25.5 / 29.4) * 100)).toBe(13);
  });

  it("o texto dos passos cita os números do exemplo", () => {
    for (const cited of ["**14 para 52**", "**perto de 60**", "**−4,4%**", "**+21,2%**"]) {
      expect(steps("rsi-or-stochastic")).toContain(cited);
    }
  });
});

describe("os tempos das cenas de indicadores", () => {
  it("cada passo começa depois do anterior e a cena acaba depois do último", () => {
    const ids = [
      "obv",
      "macd",
      "rsi",
      "stochastic",
      "rsi-or-stochastic",
      "bollinger-bands",
      "atr",
      "technical-summary",
      "reading-candles",
    ] as const;
    for (const id of ids) {
      const topic = findTopic(id);
      if (!("beats" in topic)) throw new Error(id);
      const starts = topic.beats.map((beat) => beat.start);

      expect(starts).toEqual([...starts].sort((a, b) => a - b));
      expect(new Set(starts).size).toBe(starts.length);
      expect(topic.duration).toBeGreaterThan(starts.at(-1)!);
    }
  });
});
