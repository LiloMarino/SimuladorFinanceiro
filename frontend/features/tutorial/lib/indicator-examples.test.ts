import { describe, expect, it } from "vitest";
import {
  ATR,
  averagesReading,
  BANDS,
  CANDLES,
  change,
  CLOSES,
  daysWhere,
  fallingBefore,
  HAMMER_CANDLES,
  HAMMER_DAY,
  hammerShape,
  MACD,
  macdCross,
  OBV,
  PHASES,
  RSI,
  SPIKE_DAY,
  STOCHASTIC,
  stopHit,
  summaryScore,
  TIGHT_STOP,
  WIDE_STOP,
} from "./indicator-examples";
import { findTopic } from "./topics";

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

describe("IFR", () => {
  it("bate com o servidor", () => {
    expect(RSI[13]).toBeNull();
    expect(RSI[14]).toBeCloseTo(74.7, 1);
    expect(RSI[29]).toBeCloseTo(22.2, 1);
    expect(RSI[49]).toBeCloseTo(83.7, 1);
  });

  it("fica abaixo de 30 do dia 27 ao 31 e acima de 70 do dia 43 ao 55", () => {
    const below = daysWhere((index) => (RSI[index] ?? 50) < 30, PHASES.fallStart, PHASES.rallyStart);
    const above = daysWhere((index) => (RSI[index] ?? 50) > 70, PHASES.rallyStart, PHASES.top);

    expect(below.map((index) => index + 1)).toEqual([27, 28, 29, 30, 31]);
    expect(above.map((index) => index + 1)).toEqual([43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55]);
    expect(change(42, PHASES.top)).toBeCloseTo(0.246, 3);
  });
});

describe("Bandas de Bollinger", () => {
  it("bate com o servidor", () => {
    expect(BANDS.lower[19]).toBeCloseTo(29.68, 2);
    expect(BANDS.upper[19]).toBeCloseTo(30.64, 2);
    expect(BANDS.lower[27]).toBeCloseTo(25.5, 2);
  });

  it("o fechamento fica abaixo da banda de baixo do dia 21 ao 29 e acima da de cima do dia 42 ao 46", () => {
    const below = daysWhere((index) => CLOSES[index]! < (BANDS.lower[index] ?? 0), PHASES.fallStart, PHASES.rallyStart);
    const above = daysWhere(
      (index) => CLOSES[index]! > (BANDS.upper[index] ?? Infinity),
      PHASES.rallyStart,
      PHASES.top,
    );

    expect(below.map((index) => index + 1)).toEqual([21, 22, 23, 24, 25, 26, 27, 28, 29]);
    expect(above.map((index) => index + 1)).toEqual([42, 43, 44, 45, 46]);
  });
});

describe("MACD", () => {
  it("bate com o servidor e nasce com 34 pregões", () => {
    expect(MACD.line[25]).toBeCloseTo(-1.149, 3);
    expect(MACD.signal[32]).toBeNull();
    expect(MACD.signal[33]).toBeCloseTo(-1.505, 3);
    expect(MACD.line[49]).toBeCloseTo(1.795, 3);
  });

  it("cruza para cima no dia 34 e para baixo no dia 61", () => {
    expect(macdCross("up")).toBe(33);
    expect(macdCross("down", 40)).toBe(60);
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
  it("bate com o servidor", () => {
    expect(ATR[12]).toBeNull();
    expect(ATR[13]).toBeCloseTo(0.91, 2);
    expect(ATR[54]).toBeCloseTo(1.2, 2);
    expect(ATR[69]).toBeCloseTo(1.35, 2);
  });

  it("comprando no dia 55, o stop de 50 centavos cai no dia 56 e o de 2 ATR (R$ 36,10) nunca é atingido", () => {
    expect(stopHit(TIGHT_STOP)).toBe(55);
    expect(CANDLES[55]?.low).toBe(37.3);
    expect(WIDE_STOP).toBe(36.1);
    expect(stopHit(WIDE_STOP)).toBeNull();
    expect(Math.min(...CANDLES.slice(PHASES.top + 1).map((candle) => candle.low))).toBe(36.6);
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
    const steps = findTopic("reading-averages").steps.join(" ");

    expect(steps).toContain("no dia 13, a R$ 25,60");
    expect(steps).toContain("No dia 39, a R$ 37,40: **+46,1%**");
    expect(steps).toContain("5 compras, 5 vendas e **−10,8%**");
  });
});
