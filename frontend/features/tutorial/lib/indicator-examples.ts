/**
 * O exemplo fixo dos tópicos de indicadores técnicos: 70 pregões de uma ação e as contas de cada
 * indicador, as mesmas do servidor. A cena e os testes leem os mesmos números.
 */

import { crossovers, type SeriesPoint } from "@/features/variable-income/lib/crossovers";
import { LONG_PERIOD, SHORT_PERIOD, simpleAverage } from "./concept-examples";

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

/** O dinheiro posto em cada trecho da leitura das médias. */
export const READING_STAKE = 1_000;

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
  const signals = crossovers(points(short), points(long)).map(({ date, direction }) => {
    const day = Number(date);
    return { day, direction, price: closes[day - 1] ?? 0 };
  });
  const trades = signals.flatMap((buy, index) => {
    const sell = signals[index + 1];
    return buy.direction === "up" && sell ? [{ buy, sell, change: sell.price / buy.price - 1 }] : [];
  });
  const stretch = (list: typeof trades) => {
    const factor = list.reduce((total, trade) => total * (1 + trade.change), 1);
    return { trades: list, change: factor - 1, money: READING_STAKE * factor };
  };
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
function candleAt(index: number): Candle {
  const close = CLOSES[index] ?? 0;
  const open = CLOSES[index - 1] ?? close;
  // Na alta firme entra mais gente; o dia de alta tem mais volume que o de baixa
  const base = index >= PHASES.rallyStart && index <= PHASES.top ? 16 : 10;
  const volume = index === SPIKE_DAY ? SPIKE_VOLUME : round(base * (close > open ? 1.2 : 0.9), 2);
  return {
    open,
    close,
    high: round(Math.max(open, close) + 0.3, 2),
    low: round(Math.min(open, close) - 0.3, 2),
    volume,
  };
}

export const CANDLES: readonly Candle[] = CLOSES.map((_, index) => candleAt(index));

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

/** IFR de Wilder: média dos ganhos e das perdas com peso 1/período, numa nota de 0 a 100. */
function relativeStrength(closes: readonly number[], period = 14): Series {
  const alpha = 1 / period;
  let gain = 0;
  let loss = 0;
  return closes.map((close, index) => {
    if (index === 0) return null;
    const change = close - (closes[index - 1] ?? close);
    const up = Math.max(change, 0);
    const down = Math.max(-change, 0);
    gain = index === 1 ? up : alpha * up + (1 - alpha) * gain;
    loss = index === 1 ? down : alpha * down + (1 - alpha) * loss;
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
function stochasticLines(candles: readonly Candle[], kPeriod = 14, dPeriod = 3) {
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
function averageTrueRange(candles: readonly Candle[], period = 14): Series {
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

export const RSI = relativeStrength(CLOSES);
export const BANDS = bollingerBands(CLOSES);
export const MACD = macdLines(CLOSES);
export const STOCHASTIC = stochasticLines(CANDLES);
export const ATR = averageTrueRange(CANDLES);
export const OBV = volumeBalance(CANDLES);
export const VOLUMES = CANDLES.map((candle) => candle.volume);

/** Os pregões (índices) em que a regra vale, em sequência a partir do primeiro. */
export function daysWhere(test: (index: number) => boolean, from = 0, to = CLOSES.length - 1) {
  const days: number[] = [];
  for (let index = from; index <= to; index += 1) if (test(index)) days.push(index);
  return days;
}

/**
 * O primeiro pregão a partir de `from` em que a linha do MACD passa para o lado pedido do sinal
 * (`up`: acima). No pregão em que o sinal nasce, a linha já conta do lado em que está.
 */
export function macdCross(direction: "up" | "down", from = 0) {
  const side = (value: number | null | undefined) =>
    value === null || value === undefined ? null : direction === "up" ? value > 0 : value < 0;
  for (let index = Math.max(from, 1); index < CLOSES.length; index += 1) {
    if (side(MACD.histogram[index]) && !side(MACD.histogram[index - 1])) return index;
  }
  return null;
}

/** Variação do fechamento entre dois pregões, em fração. */
export const change = (from: number, to: number) => (CLOSES[to] ?? 0) / (CLOSES[from] ?? 1) - 1;

// ATR

/** Os stops de uma compra no topo do exemplo: 50 centavos abaixo e a 2 ATR de distância. */
export const TIGHT_STOP = 38;
export const WIDE_STOP = round((CLOSES[PHASES.top] ?? 0) - 2 * (ATR[PHASES.top] ?? 0), 1);

/** O primeiro pregão depois da compra no topo em que a mínima passa abaixo do stop; `null` se nunca passa. */
export function stopHit(stop: number) {
  const index = CANDLES.findIndex((candle, day) => day > PHASES.top && candle.low < stop);
  return index === -1 ? null : index;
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
export function fallingBefore(day = HAMMER_DAY) {
  const closes = HAMMER_CANDLES.slice(day - 5, day).map((candle) => candle.close);
  const previous = closes.at(-1) ?? 0;
  const average = closes.reduce((sum, value) => sum + value, 0) / closes.length;
  return { previous, average, falling: previous < average };
}
