/**
 * O exemplo fixo dos tópicos de indicadores técnicos: 70 pregões de uma ação e as contas de cada
 * indicador, as mesmas do servidor. A cena e os testes leem os mesmos números.
 */

import { crossovers, type SeriesPoint } from "@/features/variable-income/lib/crossovers";
import { LONG_PERIOD, SHORT_PERIOD, simpleAverage } from "./concept-examples";
import { signalTrades, stretch, type Signal, type Trade } from "./signal-trades";

/**
 * Fechamentos de 70 pregões: de lado perto de R$ 30, a queda até R$ 24,30 (dia 30), a volta até
 * R$ 28,60, a alta firme até R$ 38,50 (dia 55) e de novo de lado entre R$ 36,90 e R$ 38,30.
 */
export const CLOSES: readonly number[] = [
  // De lado
  30, 30.4, 30.1, 30.6, 30.3, 29.9, 30.2, 30.5, 30.1, 29.8, 30, 30.3, 29.9, 30.2, 30.6, 30.4, 30, 29.8, 30.1, 30,
  // Queda
  29.4, 28.9, 28.1, 27.6, 26.8, 26.2, 25.5, 25, 24.6, 24.3,
  // Volta
  24.9, 25.6, 25.3, 26.2, 26.9, 26.6, 27.5, 28.1, 27.8, 28.6,
  // Alta firme
  29.4, 30.1, 30.9, 31.5, 32.3, 33, 33.6, 34.4, 35.1, 35.7, 36.4, 37, 37.6, 38.1, 38.5,
  // De lado de novo
  37.6, 38.3, 37.4, 38.2, 37.3, 38.1, 37.2, 38, 37.1, 37.9, 37, 37.8, 36.9, 37.7, 37,
];

/** Índices (contados de 0) do começo e do fim de cada trecho do exemplo. */
export const PHASES = {
  fallStart: 20,
  bottom: 29,
  rallyStart: 40,
  top: 54,
  sidewaysEnd: 69,
} as const;

/** 75 pregões: de lado perto de R$ 30, duas voltas curtas, a queda até R$ 24, um fundo comprido e a volta. */
export const WAVE_CLOSES: readonly number[] = [
  30, 30.3, 30.1, 30.4, 30.2, 29.9, 30.1, 30.3, 30, 29.8, 30.1, 30.3, 30, 30.2, 30.4, 30.1, 29.9, 30.2, 30, 30.1, 29.5,
  29, 28.7, 28.9, 29.4, 29.8, 30.2, 30, 30.5, 31, 31.6, 31.8, 31.3, 30.9, 30.5, 30.6, 30.2, 30.4, 30.1, 29.8, 29.2,
  28.6, 27.8, 27, 26.4, 25.8, 25.1, 24.6, 24.2, 24.5, 24.1, 24.4, 24.7, 24.3, 24.6, 24.2, 24.5, 24.3, 24.6, 24.4, 24.2,
  24.5, 24.7, 24.4, 24.6, 24.8, 25.4, 26.1, 26.9, 27.6, 28.4, 29.1, 29.9, 30.6, 31.2,
];

/** 100 pregões. Os 35 primeiros dão história às médias; o gráfico do MACD começa no 36º. */
const MACD_CLOSES: readonly number[] = [
  30.5, 30.8, 30.7, 30.3, 30.2, 30.6, 30.8, 30.6, 30.2, 30.2, 30.6, 30.8, 30.5, 30.2, 30.3, 30.7, 30.8, 30.5, 30.2,
  30.4, 30.8, 30.8, 30.4, 30.2, 30.4, 30.8, 30.7, 30.1, 29.6, 29, 28.5, 27.9, 27.3, 26.8, 26.4, 26.1, 25.8, 25.6, 25.5,
  25.4, 25.4, 25.7, 25.8, 26.4, 26.9, 27.2, 28, 28.5, 28.9, 29.6, 30.2, 30.5, 31.2, 31.7, 31.9, 32.4, 32.8, 32.9, 33.3,
  33.4, 33.3, 33.6, 32.1, 31.7, 31.9, 32.5, 33.3, 33.9, 34.1, 33.7, 32.9, 32.1, 31.7, 31.9, 32.5, 33.3, 33.9, 34.1,
  33.7, 32.9, 32.1, 31.7, 31.9, 32.5, 33.3, 33.9, 34.1, 33.7, 32.9, 32.1, 31.7, 31.9, 32.5, 33.3, 33.9, 34.1, 33.7,
  32.9, 32.1, 31.7,
];

/**
 * A leitura do cruzamento das médias, do 20º pregão em diante, renumerado a partir do dia 1: as médias só com os dias à
 * vista e a regra seguida à risca, comprando quando a curta passa para cima e vendendo quando passa para baixo. O
 * primeiro par é o trecho com direção; os demais, o preço de lado.
 */
export function averagesReading() {
  const closes = CLOSES.slice(PHASES.fallStart - 1);
  const short = simpleAverage(closes, SHORT_PERIOD);
  const long = simpleAverage(closes, LONG_PERIOD);
  const points = (values: Series): SeriesPoint[] =>
    values.flatMap((value, index) => (value === null ? [] : [{ date: String(index + 1), value }]));
  const signals = crossovers(points(short), points(long));
  const crossed = (direction: "up" | "down") => (day: number) =>
    signals.some((signal) => signal.date === String(day) && signal.direction === direction);
  const trades = signalTrades(closes, crossed("up"), crossed("down"));
  return { closes, short, long, trend: stretch(trades.slice(0, 1)), side: stretch(trades.slice(1)) };
}

/** O pregão de volume fora do normal, no fim de lado: uma alta de R$ 0,80 com quase 4 vezes o volume. */
export const SPIKE_DAY = 62;
const SPIKE_VOLUME = 40;

export interface Candle {
  open: number;
  high: number;
  low: number;
  close: number;
  /** Milhões de ações. */
  volume: number;
}

/** O pregão abre no fechamento anterior e a máxima e a mínima passam R$ 0,30 do corpo. */
function candleAt(closes: readonly number[], index: number): Omit<Candle, "volume"> {
  const close = closes[index] ?? 0;
  const open = closes[index - 1] ?? close;
  return { open, close, high: round(Math.max(open, close) + 0.3, 2), low: round(Math.min(open, close) - 0.3, 2) };
}

/** Na alta firme entra mais gente; o dia de alta tem mais volume que o de baixa. */
function volumeAt({ open, close }: Omit<Candle, "volume">, index: number) {
  if (index === SPIKE_DAY) return SPIKE_VOLUME;
  const base = index >= PHASES.rallyStart && index <= PHASES.top ? 16 : 10;
  return round(base * (close > open ? 1.2 : 0.9), 2);
}

export const CANDLES: readonly Candle[] = CLOSES.map((_, index) => {
  const candle = candleAt(CLOSES, index);
  return { ...candle, volume: volumeAt(candle, index) };
});

export const WAVE_CANDLES = WAVE_CLOSES.map((_, index) => candleAt(WAVE_CLOSES, index));

/**
 * 49 pregões do ATR, em [abertura, máxima, mínima, fechamento]: de lado andando R$ 1,00 por dia, a alta até R$ 34, um
 * trecho calmo e a abertura em queda do dia 47.
 */
const ATR_ROWS: readonly (readonly [number, number, number, number])[] = [
  [30, 30.7, 29.7, 30.2],
  [30.2, 30.5, 29.5, 29.8],
  [29.8, 30.5, 29.5, 30.1],
  [30.1, 30.3, 29.3, 29.6],
  [29.6, 30.2, 29.2, 29.9],
  [29.9, 30.6, 29.6, 30.4],
  [30.4, 30.7, 29.7, 30],
  [30, 30.7, 29.7, 30.3],
  [30.3, 30.5, 29.5, 29.7],
  [29.7, 30.4, 29.4, 30.1],
  [30.1, 30.8, 29.8, 30.5],
  [30.5, 30.8, 29.8, 30.1],
  [30.1, 30.4, 29.4, 29.7],
  [29.7, 30.35, 29.35, 30],
  [30, 30.5, 29.7, 30.2],
  [30.2, 30.4, 29.3, 29.7],
  [29.7, 30.4, 29.4, 30.1],
  [30.1, 30.8, 29.8, 30.6],
  [30.6, 30.9, 29.8, 30.2],
  [30.2, 31.1, 30, 30.8],
  [30.8, 31.6, 30.5, 31.3],
  [31.3, 31.6, 30.7, 31],
  [31, 31.8, 30.7, 31.6],
  [31.6, 32.4, 31.4, 32.1],
  [32.1, 32.4, 31.5, 31.8],
  [31.8, 32.7, 31.6, 32.4],
  [32.4, 33.2, 32.1, 32.9],
  [32.9, 33.1, 32.2, 32.6],
  [32.6, 33.5, 32.4, 33.2],
  [33.2, 34, 33, 33.7],
  [33.7, 33.9, 33.2, 33.5],
  [33.5, 34.3, 33.3, 34],
  [34, 34.2, 33.9, 34.1],
  [34.1, 34.2, 33.9, 34],
  [34, 34.2, 33.9, 34.1],
  [34.1, 34.3, 34, 34.2],
  [34.2, 34.3, 34, 34.1],
  [34.1, 34.3, 34, 34.2],
  [34.2, 34.3, 34, 34.1],
  [34.1, 34.3, 34, 34.2],
  [34.2, 34.4, 34.1, 34.3],
  [34.3, 34.4, 34.1, 34.2],
  [34.2, 34.4, 34.1, 34.3],
  [34.3, 34.4, 34.1, 34.2],
  [34.2, 34.4, 34.1, 34.3],
  [34.3, 34.5, 34.2, 34.4],
  [30.5, 30.9, 29.8, 30.1],
  [30.1, 30.6, 29.6, 29.9],
  [29.9, 30.5, 29.5, 30.2],
];

export const ATR_CANDLES = ATR_ROWS.map(([open, high, low, close]) => ({ open, high, low, close }));
export const ATR_CLOSES = ATR_CANDLES.map((candle) => candle.close);

function round(value: number, digits: number) {
  const factor = 10 ** digits;
  return Math.round(value * factor) / factor;
}

type Series = (number | null)[];

/** Média exponencial semeada pela média simples dos primeiros `period` valores; os vazios do começo são pulados. */
function seededAverage(values: Series, period: number, alpha: number): Series {
  const out: Series = values.map(() => null);
  let seen = 0;
  let sum = 0;
  let previous: number | null = null;
  values.forEach((value, index) => {
    if (value === null) return;
    seen += 1;
    if (previous === null) {
      sum += value;
      if (seen === period) previous = sum / period;
    } else {
      previous = alpha * value + (1 - alpha) * previous;
    }
    out[index] = previous;
  });
  return out;
}

const exponentialAverage = (values: Series, period: number) => seededAverage(values, period, 2 / (period + 1));

/** A média das altas e a das quedas de Wilder em cada pregão, com peso 1/período no dia mais recente. */
function averageMoves(closes: readonly number[], period: number) {
  const alpha = 1 / period;
  let gain = 0;
  let loss = 0;
  return closes.map((close, index) => {
    const change = close - (closes[index - 1] ?? close);
    const up = Math.max(change, 0);
    const down = Math.max(-change, 0);
    gain = index === 1 ? up : alpha * up + (1 - alpha) * gain;
    loss = index === 1 ? down : alpha * down + (1 - alpha) * loss;
    return { gain, loss };
  });
}

/** IFR de Wilder: a parte das altas no que o preço andou, numa nota de 0 a 100. */
function relativeStrength(closes: readonly number[], period = 14): Series {
  return averageMoves(closes, period).map(({ gain, loss }, index) => {
    if (index < period) return null;
    if (gain === 0 && loss === 0) return 50;
    return 100 - 100 / (1 + gain / loss);
  });
}

/** Média de 20 pregões com uma banda a 2 desvios-padrão (populacionais) acima e outra abaixo. */
function bollingerBands(closes: readonly number[], period = 20, deviations = 2) {
  const middle = simpleAverage(closes, period);
  const spread = closes.map((_, index) => {
    const mean = middle[index];
    if (mean === null || mean === undefined) return null;
    const window = closes.slice(index + 1 - period, index + 1);
    const variance = window.reduce((sum, value) => sum + (value - mean) ** 2, 0) / period;
    return Math.sqrt(variance) * deviations;
  });
  const shift = (sign: number) =>
    middle.map((mean, index) => {
      const gap = spread[index];
      return mean === null || gap === null || gap === undefined ? null : mean + sign * gap;
    });
  return { upper: shift(1), middle, lower: shift(-1) };
}

/** Linha = média exponencial de 12 menos a de 26; sinal = média exponencial de 9 da linha. */
function macdLines(closes: readonly number[], fast = 12, slow = 26, signal = 9) {
  const quick = exponentialAverage([...closes], fast);
  const slowLine = exponentialAverage([...closes], slow);
  const line = quick.map((value, index) => {
    const other = slowLine[index];
    return value === null || other === null || other === undefined ? null : value - other;
  });
  const signalLine = exponentialAverage(line, signal);
  const histogram = line.map((value, index) => {
    const other = signalLine[index];
    return value === null || other === null || other === undefined ? null : value - other;
  });
  return { line, signal: signalLine, histogram };
}

/** %K: onde o fechamento ficou entre a mínima e a máxima dos últimos 14 pregões; %D: média de 3 do %K. */
function stochasticLines(candles: readonly Omit<Candle, "volume">[], kPeriod = 14, dPeriod = 3) {
  const k: Series = candles.map((candle, index) => {
    if (index + 1 < kPeriod) return null;
    const window = candles.slice(index + 1 - kPeriod, index + 1);
    const low = Math.min(...window.map((c) => c.low));
    const high = Math.max(...window.map((c) => c.high));
    return high === low ? 50 : ((candle.close - low) / (high - low)) * 100;
  });
  const d: Series = k.map((_, index) => {
    const window = k.slice(Math.max(index + 1 - dPeriod, 0), index + 1);
    if (window.length < dPeriod || window.some((value) => value === null)) return null;
    return (window as number[]).reduce((sum, value) => sum + value, 0) / dPeriod;
  });
  return { k, d };
}

/** Média de Wilder de 14 pregões da amplitude verdadeira; o primeiro pregão usa só a amplitude. */
function averageTrueRange(candles: readonly Omit<Candle, "volume">[], period = 14): Series {
  const trueRange = candles.map((candle, index) => {
    const previous = candles[index - 1]?.close;
    if (previous === undefined) return candle.high - candle.low;
    return Math.max(candle.high - candle.low, Math.abs(candle.high - previous), Math.abs(candle.low - previous));
  });
  return seededAverage(trueRange, period, 1 / period);
}

/** Saldo de volume: soma o volume dos dias de alta e tira o dos de baixa, a partir de 0. */
function volumeBalance(candles: readonly Candle[]): number[] {
  let balance = 0;
  return candles.map((candle, index) => {
    const previous = candles[index - 1]?.close ?? candle.close;
    balance += Math.sign(candle.close - previous) * candle.volume;
    return round(balance, 2);
  });
}

// O exemplo de cada tópico

/** O índice do primeiro pregão no gráfico do OBV e o do MACD, e quantos pregões o voto do OBV olha para trás. */
const OBV_FIRST = 28;
export const OBV_LOOKBACK = 5;
const MACD_FIRST = 35;

export const RSI = relativeStrength(CLOSES);
export const BANDS = bollingerBands(CLOSES);
export const MACD = macdLines(CLOSES);
export const STOCHASTIC = stochasticLines(CANDLES);
export const OBV = volumeBalance(CANDLES);
export const VOLUMES = CANDLES.map((candle) => candle.volume);

// As leituras das cenas: a regra de cada indicador seguida à risca

const above = (values: Series, level: number) => (day: number) => (values[day - 1] ?? level) > level;
const below = (values: Series, level: number) => (day: number) => (values[day - 1] ?? level) < level;

/** O OBV do pregão 29 em diante, renumerado a partir do dia 1, com o saldo recomeçando do zero. */
export function obvReading() {
  const candles = CANDLES.slice(OBV_FIRST);
  const closes = CLOSES.slice(OBV_FIRST);
  const balance = volumeBalance(candles);
  const against = (sign: number) => (day: number) =>
    day > OBV_LOOKBACK && Math.sign(balance[day - 1]! - balance[day - 1 - OBV_LOOKBACK]!) === sign;
  const trades = signalTrades(closes, against(1), against(-1));
  return { candles, closes, balance, trend: stretch(trades.slice(0, 1)), side: stretch(trades.slice(1)) };
}

/** O MACD do 36º pregão em diante, renumerado a partir do dia 1, com as médias já cheias de história. */
export function macdReading() {
  const full = macdLines(MACD_CLOSES);
  const shown = (values: Series) => values.slice(MACD_FIRST);
  const closes = MACD_CLOSES.slice(MACD_FIRST);
  const histogram = shown(full.histogram);
  const trades = signalTrades(closes, above(histogram, 0), below(histogram, 0));
  return {
    closes,
    fast: shown(exponentialAverage([...MACD_CLOSES], 12)),
    slow: shown(exponentialAverage([...MACD_CLOSES], 26)),
    line: shown(full.line),
    signal: shown(full.signal),
    histogram,
    trend: stretch(trades.slice(0, 1)),
    side: stretch(trades.slice(1)),
  };
}

/** O dia da conta do IFR: o da menor nota da queda, com os 14 pregões anteriores à vista. */
const RSI_CALC_DAY = 30;

/** Compra com o IFR abaixo de 30 e venda acima de 70; `hold` é a mesma compra levada até o topo. */
export function rsiReading() {
  const trades = signalTrades(CLOSES, below(RSI, 30), above(RSI, 70));
  const { buy } = trades[0]!;
  const top = { day: PHASES.top + 1, price: CLOSES[PHASES.top]! };
  return {
    rsi: RSI,
    calc: { day: RSI_CALC_DAY, ...averageMoves(CLOSES, 14)[RSI_CALC_DAY - 1]! },
    rule: stretch(trades),
    hold: stretch([{ buy, sell: top, change: top.price / buy.price - 1 }]),
  };
}

/** Duas ações que só vão e voltam, com passos de tamanhos diferentes: os últimos 14 pregões e o IFR do último. */
export const SWINGS = [0.2, 1].map((step) => {
  const closes = Array.from({ length: 60 }, (_, i) => (i % 2 ? 30 + step : 30));
  return { step, closes: closes.slice(-14), rsi: relativeStrength(closes).at(-1)! };
});

/** A nota de 0 a 100 sem casas. O resto do ponto flutuante sai antes, e o meio exato sobe. */
export const wholeNote = (value: number) => Math.round(Number(value.toFixed(6)));

/** Compra com o %K abaixo de 20 e venda acima de 80: a primeira volta acerta e a segunda cai junto com o chão. */
export function stochasticReading() {
  const { k, d } = stochasticLines(WAVE_CANDLES);
  const trades = signalTrades(WAVE_CLOSES, below(k, 20), above(k, 80));
  return { k, d, hit: stretch(trades.slice(0, 1)), miss: stretch(trades.slice(1)) };
}

/** A primeira operação de cada regra sobre o mesmo preço, para pôr o IFR e o %K lado a lado. */
export function comparisonReading() {
  const { k } = STOCHASTIC;
  const trades = signalTrades(CLOSES, below(k, 20), above(k, 80));
  return { k, rsi: RSI, position: stretch(trades.slice(0, 1)), strength: rsiReading().rule };
}

/** Compra com o fechamento abaixo da faixa e venda com ele acima: uma volta que acerta e uma queda que engana. */
export function bollingerReading() {
  const bands = bollingerBands(WAVE_CLOSES);
  const under = (day: number) => WAVE_CLOSES[day - 1]! < (bands.lower[day - 1] ?? -Infinity);
  const over = (day: number) => WAVE_CLOSES[day - 1]! > (bands.upper[day - 1] ?? Infinity);
  const trades = signalTrades(WAVE_CLOSES, under, over);
  return { ...bands, under, over, hit: stretch(trades.slice(0, 1)), miss: stretch(trades.slice(1)) };
}

// ATR

/** A folga curta, em reais, e a folga em vezes o ATR das duas proteções comparadas. */
const TIGHT_ROOM = 0.5;
export const ATR_MULTIPLE = 2;
/** A compra no vai e vem, o topo até onde ela vai e a compra depois dos dias calmos. */
const RULER_BUY_DAY = 14;
const PEAK_DAY = 32;
const CALM_BUY_DAY = 46;

const atrDay = (day: number): Signal => ({ day, price: ATR_CLOSES[day - 1]! });

const trade = (buy: Signal, sell: Signal): Trade => ({ buy, sell, change: sell.price / buy.price - 1 });

/**
 * A venda pela proteção: no primeiro pregão em que a mínima toca o preço dela, e na abertura quando o pregão já abre
 * embaixo. `null` enquanto ela nunca é tocada.
 */
function protectionSale(buy: Signal, stop: number): Signal | null {
  const index = ATR_CANDLES.findIndex((candle, i) => i + 1 > buy.day && candle.low <= stop);
  return index === -1 ? null : { day: index + 1, price: Math.min(ATR_CANDLES[index]!.open, stop) };
}

/** As duas compras da cena do ATR, cada uma com a proteção dela, arredondada para os 10 centavos. */
export function atrReading() {
  const atr = averageTrueRange(ATR_CANDLES);
  const buy = atrDay(RULER_BUY_DAY);
  const late = atrDay(CALM_BUY_DAY);
  const tightStop = buy.price - TIGHT_ROOM;
  const wideStop = round(buy.price - ATR_MULTIPLE * atr[buy.day - 1]!, 1);
  const lateStop = round(late.price - ATR_MULTIPLE * atr[late.day - 1]!, 1);
  return {
    atr,
    tightStop,
    wideStop,
    lateStop,
    tight: stretch([trade(buy, protectionSale(buy, tightStop)!)]),
    wide: stretch([trade(buy, atrDay(PEAK_DAY))]),
    gap: stretch([trade(late, protectionSale(late, lateStop)!)]),
  };
}

// Resumo técnico

export type Vote = "buy" | "neutral" | "sell";

export interface SummaryVote {
  name: string;
  /** `null`: o indicador ainda não tem pregões para votar. */
  vote: Vote | null;
}

const priceVote = (close: number, average: number | null | undefined): Vote | null =>
  average === null || average === undefined ? null : close > average ? "buy" : close < average ? "sell" : "neutral";

const bandVote = (value: number | null | undefined, high: number, low: number): Vote | null =>
  value === null || value === undefined ? null : value > high ? "sell" : value < low ? "buy" : "neutral";

/** O voto de cada indicador com lado no fechamento do pregão `index`, pelas regras fixas do Resumo técnico. */
function summaryVotes(index: number): SummaryVote[] {
  const close = CLOSES[index] ?? 0;
  const sma = simpleAverage(CLOSES, 20)[index];
  const ema = exponentialAverage([...CLOSES], 50)[index];
  const upper = BANDS.upper[index];
  const lower = BANDS.lower[index];
  const bollinger: Vote | null =
    upper === null || upper === undefined || lower === null || lower === undefined
      ? null
      : close > upper
        ? "sell"
        : close < lower
          ? "buy"
          : "neutral";
  const histogram = MACD.histogram[index];
  const balance = OBV[index] ?? 0;
  const before = OBV[index - 5];
  return [
    { name: "MMS 20", vote: priceVote(close, sma) },
    { name: "MME 50", vote: priceVote(close, ema) },
    { name: "Bollinger", vote: bollinger },
    { name: "IFR", vote: bandVote(RSI[index], 70, 30) },
    {
      name: "MACD",
      vote:
        histogram === null || histogram === undefined
          ? null
          : histogram > 0
            ? "buy"
            : histogram < 0
              ? "sell"
              : "neutral",
    },
    { name: "Estocástico", vote: bandVote(STOCHASTIC.k[index], 80, 20) },
    {
      name: "OBV",
      vote: before === undefined ? null : balance > before ? "buy" : balance < before ? "sell" : "neutral",
    },
  ];
}

/** A nota do resumo: (compras − vendas) ÷ indicadores que votaram. */
export function summaryScore(index: number) {
  const votes = summaryVotes(index);
  const counted = votes.filter((vote) => vote.vote !== null).length;
  const buys = votes.filter((vote) => vote.vote === "buy").length;
  const sells = votes.filter((vote) => vote.vote === "sell").length;
  return { votes, buys, sells, counted, score: (buys - sells) / counted };
}

/** Os dias que a cena do resumo cita: os dois em que a nota engana e o da Compra forte que acerta. */
const EARLY_DAY = 27;
const EXIT_DAY = 32;
const CALL_DAY = 37;

/** A alta até o topo vista de quem comprou no dia da Compra forte e de quem saiu no dia da Venda. */
export function summaryReading() {
  const at = (day: number): Signal => ({ day, price: CLOSES[day - 1]! });
  const top = at(PHASES.top + 1);
  const call = at(CALL_DAY);
  const exit = at(EXIT_DAY);
  return {
    early: at(EARLY_DAY),
    bottom: at(PHASES.bottom + 1),
    exit,
    call,
    top,
    gained: stretch([trade(call, top)]),
    missed: stretch([trade(exit, top)]),
  };
}

// Padrão de vela

/**
 * Treze velas para o martelo: a queda, o martelo no pregão 8 (abre a R$ 24,60, desce a R$ 23,40 e
 * fecha a R$ 25,00) e os 5 pregões seguintes.
 */
export const HAMMER_CANDLES: readonly Omit<Candle, "volume">[] = [
  { open: 30.4, high: 30.6, low: 29.8, close: 30 },
  { open: 30, high: 30.2, low: 29, close: 29.2 },
  { open: 29.2, high: 29.4, low: 28.3, close: 28.5 },
  { open: 28.5, high: 28.7, low: 27.4, close: 27.6 },
  { open: 27.6, high: 27.8, low: 26.6, close: 26.8 },
  { open: 26.8, high: 27, low: 25.8, close: 26 },
  { open: 26, high: 26.2, low: 25.1, close: 25.3 },
  { open: 24.6, high: 25.1, low: 23.4, close: 25 },
  { open: 25, high: 25.8, low: 24.8, close: 25.6 },
  { open: 25.6, high: 26.5, low: 25.4, close: 26.3 },
  { open: 26.3, high: 26.6, low: 25.9, close: 26.1 },
  { open: 26.1, high: 27.2, low: 25.9, close: 27 },
  { open: 27, high: 27.8, low: 26.8, close: 27.6 },
];

export const HAMMER_DAY = 7;

/** O martelo que erra, perto de R$ 40: a mesma queda e a mesma forma, e o preço segue caindo nos 5 pregões. */
export const HAMMER_MISS_CANDLES: readonly Omit<Candle, "volume">[] = [
  { open: 45.4, high: 45.6, low: 44.6, close: 44.8 },
  { open: 44.8, high: 45, low: 43.8, close: 44 },
  { open: 44, high: 44.2, low: 43, close: 43.2 },
  { open: 43.2, high: 43.4, low: 42.2, close: 42.4 },
  { open: 42.4, high: 42.6, low: 41.4, close: 41.6 },
  { open: 41.6, high: 41.8, low: 40.7, close: 40.9 },
  { open: 40.9, high: 41.1, low: 40.1, close: 40.3 },
  { open: 39.8, high: 40.3, low: 38.6, close: 40.2 },
  { open: 40.2, high: 40.4, low: 39.3, close: 39.5 },
  { open: 39.5, high: 39.7, low: 38.8, close: 39 },
  { open: 39, high: 39.2, low: 38.2, close: 38.4 },
  { open: 38.4, high: 38.6, low: 37.8, close: 38 },
  { open: 38, high: 38.2, low: 37.2, close: 37.4 },
];

/** As medidas da vela que o jogo confere para chamar de martelo. */
export function hammerShape(candle = HAMMER_CANDLES[HAMMER_DAY]) {
  if (!candle) throw new Error("O exemplo precisa do martelo");
  const top = Math.max(candle.open, candle.close);
  const bottom = Math.min(candle.open, candle.close);
  const body = top - bottom;
  return {
    body,
    range: candle.high - candle.low,
    upper: candle.high - top,
    lower: bottom - candle.low,
  };
}

/** Tendência de queda antes do padrão: o fechamento anterior abaixo da média dos 5 fechamentos até ele. */
export function fallingBefore(day = HAMMER_DAY, candles = HAMMER_CANDLES) {
  const closes = candles.slice(day - 5, day).map((candle) => candle.close);
  const previous = closes.at(-1) ?? 0;
  const average = closes.reduce((sum, value) => sum + value, 0) / closes.length;
  return { previous, average, falling: previous < average };
}
