/** Contas dos exemplos fixos dos tópicos de conceito: a cena e os testes leem os mesmos números. */

import { crossovers, type SeriesPoint } from "@/features/variable-income/lib/crossovers";

// Alavancagem

const LEVERAGE_OWN = 10_000;
const LEVERAGE_BORROWED = 10_000;
const LEVERAGE_DROP = 0.1;

interface LeverageState {
  /** O que está investido. */
  assets: number;
  debt: number;
  /** Patrimônio líquido: o que o jogador tem menos o que deve. */
  equity: number;
  /** Dívida ÷ patrimônio líquido. */
  leverage: number;
}

const leverageState = (assets: number, debt: number): LeverageState => ({
  assets,
  debt,
  equity: assets - debt,
  leverage: debt / (assets - debt),
});

/** Antes e depois de a ação cair: a dívida fica, e a perda sai inteira do dinheiro do jogador. */
export function leverageExample() {
  const before = leverageState(LEVERAGE_OWN + LEVERAGE_BORROWED, LEVERAGE_BORROWED);
  const after = leverageState(before.assets * (1 - LEVERAGE_DROP), LEVERAGE_BORROWED);
  const loss = before.assets - after.assets;
  return { drop: LEVERAGE_DROP, before, after, loss, lossOfOwn: loss / before.equity };
}

// Corte de perdas forçado

/** Fração mínima da operação que precisa ser do jogador (backend: CALL_FLOOR). */
export const CALL_FLOOR = 0.3;

export const MARGIN_EXAMPLE = {
  size: 100,
  debt: 2_000,
  /** Fechamento de cada dia; o último é a abertura em que a operação é vendida. */
  prices: [40, 37, 34, 31, 28, 27],
  /** Dia (índice de `prices`) do primeiro fechamento abaixo do preço da chamada. */
  callDay: 4,
  saleDay: 5,
} as const;

/** Parte do jogador na operação a esse preço: (valor − dívida) ÷ valor. */
export function ownShare(price: number) {
  const value = price * MARGIN_EXAMPLE.size;
  return (value - MARGIN_EXAMPLE.debt) / value;
}

/** O fechamento em que a parte do jogador cai a 30%: dívida ÷ 0,7 ÷ quantidade. */
export const callPrice = () => MARGIN_EXAMPLE.debt / (1 - CALL_FLOOR) / MARGIN_EXAMPLE.size;

/** O que sobra dos R$ 2.000 do jogador quando a operação é vendida a esse preço. */
export const leftAfterSale = (price: number) => price * MARGIN_EXAMPLE.size - MARGIN_EXAMPLE.debt;

// Médias móveis

/** Fechamentos de 14 pregões. */
export const AVERAGE_PRICES = [30, 29, 30, 28, 27, 28, 26, 25, 27, 28, 31, 30, 32, 33] as const;
export const SHORT_PERIOD = 3;
export const LONG_PERIOD = 5;

/** Média simples dos últimos `period` fechamentos; os primeiros dias, sem janela completa, ficam sem valor. */
export function simpleAverage(values: readonly number[], period: number): (number | null)[] {
  return values.map((_, index) => {
    if (index + 1 < period) return null;
    const window = values.slice(index + 1 - period, index + 1);
    return window.reduce((sum, value) => sum + value, 0) / period;
  });
}

/** Fechamentos de 25 pregões: os 14 do exemplo, a virada para baixo e um mercado que anda de lado. */
export const READING_PRICES: readonly number[] = [...AVERAGE_PRICES, 31, 28, 25, 24, 26, 24, 26, 24, 26, 24, 26];

interface AverageSignal {
  /** Pregão do cruzamento, contado de 1. */
  day: number;
  /** `up`: a média curta passou para cima da longa. */
  direction: "up" | "down";
  /** O fechamento do dia do cruzamento. */
  price: number;
  short: number;
  long: number;
}

/** Os cruzamentos da média curta com a longa, achados pela mesma conta do gráfico do app. */
export function averageSignals(): AverageSignal[] {
  const short = simpleAverage(READING_PRICES, SHORT_PERIOD);
  const long = simpleAverage(READING_PRICES, LONG_PERIOD);
  const toPoints = (values: (number | null)[]): SeriesPoint[] =>
    values.flatMap((value, index) => (value === null ? [] : [{ date: String(index + 1), value }]));

  return crossovers(toPoints(short), toPoints(long)).map(({ date, direction }) => {
    const day = Number(date);
    return {
      day,
      direction,
      price: READING_PRICES[day - 1] ?? 0,
      short: short[day - 1] ?? 0,
      long: long[day - 1] ?? 0,
    };
  });
}

/** O quanto o preço já andou quando cada sinal chega: a mínima antes da alta e o pico antes da queda. */
export function signalLag() {
  const [up, down] = averageSignals();
  if (!up || !down) throw new Error("O exemplo precisa de um cruzamento para cima e outro para baixo");

  const extreme = (until: number, pick: (...values: number[]) => number) => {
    const price = pick(...READING_PRICES.slice(0, until));
    return { price, day: READING_PRICES.indexOf(price) + 1 };
  };
  const low = extreme(up.day, Math.min);
  const peak = extreme(down.day, Math.max);
  return {
    up: { low, signal: up, rise: up.price / low.price - 1 },
    down: { peak, signal: down, drop: 1 - down.price / peak.price },
  };
}

/** Os cruzamentos do trecho de lado (depois do primeiro sinal de baixa) e o que o primeiro par custa a quem seguiu os sinais. */
export function sidewaysSignals() {
  const signals = averageSignals().slice(2);
  const [buy, sell] = signals;
  if (!buy || !sell) throw new Error("O trecho de lado precisa de um sinal de alta e um de baixa");
  return { signals, buyPrice: buy.price, sellPrice: sell.price, lossPerShare: buy.price - sell.price };
}

// Nota de risco

/** Os três componentes da nota, com a regra do backend: alavancagem 40 − 40·x, volatilidade 30·(1 − v÷45%), atrasos 30 − 10·n. */
const RATING_EXAMPLE = { debtShare: 0.25, volatility: 0.18, delays: 0 };

export const RATING_PARTS_MAX = { leverage: 40, volatility: 30, payments: 30 } as const;

export function ratingExample() {
  const { debtShare, volatility, delays } = RATING_EXAMPLE;
  const leverage = Math.round(Math.max(RATING_PARTS_MAX.leverage - 40 * debtShare, 0));
  const volatilityPoints = Math.round(Math.max(RATING_PARTS_MAX.volatility * (1 - volatility / 0.45), 0));
  const payments = Math.round(Math.max(RATING_PARTS_MAX.payments - 10 * delays, 0));
  const points = { leverage, volatility: volatilityPoints, payments };
  return { ...RATING_EXAMPLE, points, total: leverage + volatilityPoints + payments };
}

/** Faixas da nota: pontos mínimos de cada letra, da pior para a melhor. */
export const RATING_BANDS = [
  { grade: "D", from: 0 },
  { grade: "CCC", from: 30 },
  { grade: "B", from: 40 },
  { grade: "BB", from: 50 },
  { grade: "BBB", from: 60 },
  { grade: "A", from: 70 },
  { grade: "AA", from: 80 },
  { grade: "AAA", from: 90 },
] as const;

/** A letra da maior faixa que os pontos alcançam. */
export function gradeFor(points: number) {
  return RATING_BANDS.reduce((found, band) => (points >= band.from ? band : found), RATING_BANDS[0]).grade;
}

/** Juro (acima da SELIC) e limite de dívida da nota A, do exemplo. */
export const GRADE_A_TERMS = { spread: 0.05, debtLimit: 0.6 } as const;

// Correlação

/** Retornos diários, em %, de quatro ativos ao longo de 8 pregões. */
export const RETURNS = {
  a: [1.0, -2.0, 1.5, -1.0, 2.0, -1.5, 0.5, 1.0],
  together: [0.8, -1.5, 1.2, -0.4, 1.6, -1.0, 0.9, 0.4],
  unrelated: [-0.5, -1.5, 0.5, 1.0, 1.0, 1.5, -1.0, -1.5],
  opposite: [-0.5, 1.0, -0.5, 1.0, -1.5, 1.0, 0.0, -1.0],
} as const;

/** Correlação de Pearson, a mesma do backend: covariância ÷ (desvio de x · desvio de y). */
export function pearson(x: readonly number[], y: readonly number[]) {
  const mean = (values: readonly number[]) => values.reduce((sum, value) => sum + value, 0) / values.length;
  const mx = mean(x);
  const my = mean(y);
  let covariance = 0;
  let varianceX = 0;
  let varianceY = 0;
  x.forEach((value, index) => {
    covariance += (value - mx) * ((y[index] ?? 0) - my);
    varianceX += (value - mx) ** 2;
    varianceY += ((y[index] ?? 0) - my) ** 2;
  });
  return covariance / Math.sqrt(varianceX * varianceY);
}

// Ordem a mercado e limitada

interface BookOffer {
  price: number;
  size: number;
}

/** O livro da dica "De onde vêm essas ofertas" (preço típico R$ 12,33): ofertas da mais próxima do preço típico para a mais distante. */
export const ORDER_BOOK_EXAMPLE = {
  sells: [
    { price: 12.35, size: 200 },
    { price: 12.37, size: 300 },
    { price: 12.4, size: 500 },
  ],
  buys: [
    { price: 12.33, size: 400 },
    { price: 12.31, size: 300 },
    { price: 12.28, size: 600 },
  ],
  /** Quantidade que o jogador quer comprar, nas duas ordens. */
  quantity: 400,
  /** Preço da ordem limitada: abaixo da melhor compra, então espera na fila. */
  limitPrice: 12.3,
} as const satisfies { sells: readonly BookOffer[]; buys: readonly BookOffer[]; quantity: number; limitPrice: number };

/** A ordem a mercado percorre as vendas da mais barata para a mais cara até completar a quantidade. */
function marketFill(sells: readonly BookOffer[], quantity: number) {
  let missing = quantity;
  const fills: BookOffer[] = [];
  for (const offer of sells) {
    const size = Math.min(offer.size, missing);
    if (size <= 0) break;
    fills.push({ price: offer.price, size });
    missing -= size;
  }
  const total = fills.reduce((sum, fill) => sum + fill.price * fill.size, 0);
  return { fills, total, average: total / (quantity - missing) };
}

/** Quanto a compra custa a mercado e na limitada, com a mesma quantidade. */
export function orderTypesExample() {
  const { sells, quantity, limitPrice } = ORDER_BOOK_EXAMPLE;
  const market = marketFill(sells, quantity);
  const limitTotal = limitPrice * quantity;
  return { market, limitTotal, saving: market.total - limitTotal };
}

// Fundamentos de investir

/** Juros compostos: R$ 10.000 a 10% ao ano, por 10 anos. */
export const COMPOUND = { start: 10_000, rate: 0.1, years: 10 } as const;

/** Um ano de juros compostos, separado em três partes: o começo, os juros sobre o começo e os juros sobre juros. */
export function compoundYear(year: number) {
  const total = COMPOUND.start * (1 + COMPOUND.rate) ** year;
  const simpleInterest = COMPOUND.start * COMPOUND.rate * year;
  return {
    total,
    simple: COMPOUND.start + simpleInterest,
    simpleInterest,
    interestOnInterest: total - COMPOUND.start - simpleInterest,
  };
}

/**
 * Linha do tempo dos juros compostos: cada trecho começa num instante, pertence a um passo do texto e
 * mostra o exemplo até o ano `year`. O ano 1 e o ano 2 entram um de cada vez; do 3 ao 10 correm seguidos.
 */
export const COMPOUND_TIMELINE = [
  { start: 0, step: 0, year: 0 },
  { start: 0.6, step: 0, year: 1 },
  { start: 4.2, step: 1, year: 1 },
  { start: 4.8, step: 1, year: 2 },
  { start: 8.4, step: 2, year: 2 },
  ...Array.from({ length: COMPOUND.years - 2 }, (_, index) => ({
    start: Math.round((9 + index * 0.65) * 100) / 100,
    step: 2,
    year: index + 3,
  })),
  { start: 14.6, step: 3, year: COMPOUND.years },
] as const;

/** Risco e retorno: o retorno de cada ano dos dois ativos. */
export const RISK_RETURNS = {
  steady: [0.1, 0.1, 0.1, 0.1, 0.1],
  bumpy: [0.3, 0.3, -0.3, 0.2, 0.2],
} as const;

/** O valor de R$ 10.000 ano a ano, do ano 0 ao último. */
export function growth(returns: readonly number[], start = 10_000) {
  return returns.reduce<number[]>((path, rate) => [...path, (path.at(-1) ?? start) * (1 + rate)], [start]);
}

/** Diversificação: R$ 10.000 numa ação que cai 40%, ou divididos em cinco ações. */
export const DIVERSIFIED = { total: 10_000, returns: [-0.4, -0.1, 0.05, 0.1, 0.15] } as const;

export function diversifiedResult() {
  const share = DIVERSIFIED.total / DIVERSIFIED.returns.length;
  const parts = DIVERSIFIED.returns.map((rate) => share * (1 + rate));
  const concentrated = DIVERSIFIED.total * (1 + DIVERSIFIED.returns[0]);
  const spread = parts.reduce((sum, part) => sum + part, 0);
  return { share, parts, concentrated, spread };
}

/** Retorno real: o rendimento descontada a inflação, (1 + rendimento) / (1 + inflação) − 1. */
export const realReturn = (nominal: number, inflation: number) => (1 + nominal) / (1 + inflation) - 1;

/** Liquidez: dois CDBs com o CDI a 10% ao ano, por 24 meses. */
export const LIQUIDITY = {
  start: 10_000,
  cdi: 0.1,
  daily: 1,
  locked: 1.15,
  months: 24,
  needMonth: 8,
  need: 3_000,
} as const;

/** O saldo de um CDB mês a mês, rendendo `share` do CDI. */
export function cdbPath(share: number) {
  const annual = LIQUIDITY.cdi * share;
  return Array.from({ length: LIQUIDITY.months + 1 }, (_, month) => LIQUIDITY.start * (1 + annual) ** (month / 12));
}

// Boleta e renda variável

/** O livro do exemplo: o preço típico do dia e as ofertas do Mercado em volta dele. */
export const BOOK_EXAMPLE = {
  high: 12.67,
  low: 12.13,
  close: 12.2,
  sells: [12.39, 12.37, 12.35],
  buys: [12.33, 12.31, 12.29],
} as const;

export const typicalPrice = ({ high, low, close }: { high: number; low: number; close: number }) =>
  (high + low + close) / 3;

/** Preço médio: duas compras da mesma ação a preços diferentes. */
export const AVERAGE_LOTS = [
  { size: 100, price: 20 },
  { size: 100, price: 24 },
] as const;

export function averagePrice(lots: readonly { size: number; price: number }[]) {
  const size = lots.reduce((sum, lot) => sum + lot.size, 0);
  const cost = lots.reduce((sum, lot) => sum + lot.size * lot.price, 0);
  return { size, cost, average: cost / size };
}

/** Os níveis que o desenho de Fibonacci traça entre a mínima e a máxima de uma subida. */
export const FIB_SWING = { low: 10, high: 20, levels: [0.236, 0.382, 0.5, 0.618] } as const;

/** O preço de um nível de correção da subida: a máxima menos a fração do caminho. */
export const retracement = (level: number) => FIB_SWING.high - (FIB_SWING.high - FIB_SWING.low) * level;

/** Marcação a mercado: R$ 20.000 num Prefixado de 5 anos a 11,80%, olhado 2 anos depois da compra, quando o título novo paga 13,52%. */
export const MARK_TO_MARKET = { start: 20_000, term: 5, elapsed: 2, rate: 0.118, marketRate: 0.1352 } as const;

/**
 * Valor pela curva (cresce à taxa travada), valor no vencimento e preço de mercado hoje: o
 * vencimento descontado pela taxa do dia pelos anos que faltam. A taxa de mercado do gráfico
 * sobe da taxa travada até a de hoje e fica lá.
 */
export function markToMarketExample() {
  const { start, term, elapsed, rate, marketRate } = MARK_TO_MARKET;
  const maturity = start * (1 + rate) ** term;
  const curve = Array.from({ length: term + 1 }, (_, year) => start * (1 + rate) ** year);
  const market = curve.map((_, year) => {
    const yearRate = rate + ((marketRate - rate) * Math.min(year, elapsed)) / elapsed;
    return maturity / (1 + yearRate) ** (term - year);
  });
  return {
    curve,
    market,
    maturity,
    today: { curve: curve[elapsed] ?? 0, market: market[elapsed] ?? 0 },
    markdown: (market[elapsed] ?? 0) - (curve[elapsed] ?? 0),
  };
}
