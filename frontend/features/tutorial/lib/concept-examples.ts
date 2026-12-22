/** Contas dos exemplos fixos dos tópicos de conceito: a cena e os testes leem os mesmos números. */

import { crossovers, type SeriesPoint } from "@/features/variable-income/lib/crossovers";
import { displayNumericDayMonth, parseLocalDate } from "@/shared/lib/utils/display";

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

/** Onde pôr o dinheiro: R$ 10.000 por 12 meses em cada lugar, na mesma régua de R$ 7.600 a R$ 13.000. */
export const OPTIONS = {
  start: 10_000,
  months: 12,
  cdi: 0.1,
  stockUp: 12_500,
  stockDown: 8_000,
  fundGrossRate: 0.12,
  fundFeeRate: 0.02,
  sellMonth: 7,
  min: 7_600,
  max: 13_000,
} as const;

// Oscilação ilustrativa do dia a dia: some no mês 0 e no mês 12, onde cada curva chega ao valor combinado
const wiggle = (month: number, seed: number) =>
  0.6 * Math.sin(2.3 * month + seed) + 0.4 * Math.sin(5.7 * month + 2 * seed);
const swing = (month: number) => Math.sin((Math.PI * month) / OPTIONS.months);

/** O valor, mês a mês, de cada lugar: ações (o ano bom e o ruim), renda fixa, o preço do dia do Tesouro e a cota do fundo. */
export const optionValue = {
  stockUp: (month: number) =>
    OPTIONS.start +
    ((OPTIONS.stockUp - OPTIONS.start) * month) / OPTIONS.months +
    650 * swing(month) * wiggle(month, 1),
  stockDown: (month: number) =>
    OPTIONS.start -
    ((OPTIONS.start - OPTIONS.stockDown) * month) / OPTIONS.months +
    650 * swing(month) * wiggle(month, 2.4),
  fixed: (month: number) => OPTIONS.start * (1 + OPTIONS.cdi) ** (month / OPTIONS.months),
  treasuryPrice: (month: number) =>
    optionValue.fixed(month) +
    ((OPTIONS.months - month) / OPTIONS.months) * Math.min(1, month / 1.5) * (480 * Math.sin(1.7 * month) - 300),
  fundGross: (month: number) =>
    OPTIONS.start * (1 + OPTIONS.fundGrossRate) ** (month / OPTIONS.months) + 420 * swing(month) * wiggle(month, 4.1),
  fundNet: (month: number) => optionValue.fundGross(month) * (1 - (OPTIONS.fundFeeRate * month) / OPTIONS.months),
};

/** O que a taxa do fundo tirou da carteira da gestora ao fim dos 12 meses. */
export const fundFee = () => optionValue.fundGross(OPTIONS.months) - optionValue.fundNet(OPTIONS.months);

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

/** O dinheiro em quadrados de R$ 100: a ação única tem 100 e cada uma das cinco pilhas tem 20. */
export const SQUARE = 100;

/** As cinco ações, com quantos quadrados cada uma ganha (+) ou perde (−) no ano. */
export const DIVERSIFIED_PILES = ["Varejo", "Banco", "Energia", "Mineração", "Saúde"].map((name, index) => ({
  name,
  squares: DIVERSIFIED.total / DIVERSIFIED.returns.length / SQUARE,
  change: Math.round(((DIVERSIFIED.total / DIVERSIFIED.returns.length) * (DIVERSIFIED.returns[index] ?? 0)) / SQUARE),
  rate: DIVERSIFIED.returns[index] ?? 0,
}));

/** O total em reais das cinco pilhas depois de `changed` delas terem mudado, na ordem em que entram. */
export function pilesTotal(changed: number) {
  return DIVERSIFIED_PILES.reduce(
    (sum, pile, index) => sum + (pile.squares + (index < changed ? pile.change : 0)) * SQUARE,
    0,
  );
}

/** Retorno real: o rendimento descontada a inflação, (1 + rendimento) / (1 + inflação) − 1. */
export const realReturn = (nominal: number, inflation: number) => (1 + nominal) / (1 + inflation) - 1;

/** Inflação e retorno real: R$ 10.000 por um ano, com a inflação a 6% e o rendimento a 5% ou a 8%. */
export const REAL = { start: 10_000, inflation: 0.06, low: 0.05, high: 0.08 } as const;

/** Liquidez: dois CDBs com o CDI a 10% ao ano, por 24 meses. */
export const LIQUIDITY = {
  start: 10_000,
  cdi: 0.1,
  daily: 1,
  locked: 1.15,
  months: 24,
  needMonth: 8,
  need: 3_000,
  businessDaysPerMonth: 21,
  overdraftSpread: 0.0702,
} as const;

const CDI_DAILY = (1 + LIQUIDITY.cdi) ** (1 / (LIQUIDITY.businessDaysPerMonth * 12)) - 1;

/** O saldo de um CDB depois de `months` meses, rendendo `share` do CDI: o motor rende por dia útil. */
export function cdbValue(share: number, months: number) {
  return LIQUIDITY.start * (1 + CDI_DAILY * share) ** (LIQUIDITY.businessDaysPerMonth * months);
}

/** A taxa diária do CDI e a do CDB que paga `share` dele. */
export const cdbDailyRate = (share: number) => CDI_DAILY * share;

/** Quanto o CDB de prazo rende a mais que o de liquidez diária até o vencimento. */
export const lockedAdvantage = () =>
  cdbValue(LIQUIDITY.locked, LIQUIDITY.months) - cdbValue(LIQUIDITY.daily, LIQUIDITY.months);

/** Cheque especial: a SELIC do mês mais o spread do jogo. */
export const overdraftMonthlyRate = () => (1 + LIQUIDITY.cdi) ** (1 / 12) - 1 + LIQUIDITY.overdraftSpread;

/** O juro do cheque especial sobre a conta de R$ 3.000 depois de `months` meses de caixa negativo. */
export function overdraftCost(months: number) {
  const daily = (1 + overdraftMonthlyRate()) ** (1 / LIQUIDITY.businessDaysPerMonth) - 1;
  return LIQUIDITY.need * ((1 + daily) ** (LIQUIDITY.businessDaysPerMonth * months) - 1);
}

/** A previsão da meta: R$ 930.000 de patrimônio numa meta de R$ 1.500.000, com R$ 120.000 de ganho nos últimos 12 meses. */
export const GOAL = { target: 1_500_000, worth: 930_000, gain12: 120_000, window: 12 } as const;

/** O ritmo é o ganho médio por mês da janela; os meses até a meta são o que falta dividido pelo ritmo. */
export const goalPace = (gain: number = GOAL.gain12) => gain / GOAL.window;
export const monthsToGoal = (pace: number) => (GOAL.target - GOAL.worth) / pace;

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
  { size: 300, price: 24 },
] as const;
export const AVERAGE_SALE = 25;

export function averagePrice(lots: readonly { size: number; price: number }[]) {
  const size = lots.reduce((sum, lot) => sum + lot.size, 0);
  const cost = lots.reduce((sum, lot) => sum + lot.size * lot.price, 0);
  return { size, cost, average: cost / size };
}

/** Os níveis que o desenho de Fibonacci traça entre a mínima e a máxima de uma subida. */
export const FIB_SWING = { low: 10, high: 20, levels: [0.236, 0.382, 0.5, 0.618] } as const;
/** Fechamentos da subida, da mínima à máxima. */
export const FIB_RISE = [
  10, 10.6, 10.3, 11.2, 11.8, 11.4, 12.5, 13.1, 12.8, 13.9, 14.6, 14.2, 15.4, 16.1, 15.8, 17, 17.6, 17.3, 18.6, 19.3,
  20,
] as const;
/** A queda até o nível de 38,2% e a volta, a partir da máxima; `FIB_BOTTOM` é o índice do fundo. */
export const FIB_PULLBACK = [20, 19.4, 19.7, 18.6, 18, 17.4, 16.7, 16.18, 16.6, 17.2, 17, 17.9, 18.5] as const;
export const FIB_BOTTOM = 7;
/** O outro caminho a partir do fundo: a queda que atravessa todos os níveis. */
export const FIB_FAILURE = [16.18, 15.8, 15, 14.4, 13.6, 13.1, 12.8] as const;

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

// Prêmio de risco do Tesouro

/** Dívida ÷ PIB (em %) a partir da qual o Tesouro cobra prêmio, e o ritmo da curva (backend: budget.premium). */
const PREMIUM_FLOOR = 50;
const PREMIUM_PACE = 0.02;
const PREMIUM_SCALE = 2;

/** O prêmio, em pontos percentuais ao ano, que a dívida (em % do PIB) soma à taxa dos títulos novos: 2 × (e^(0,02 × pontos acima de 50) − 1). */
export const treasuryPremium = (debt: number) =>
  debt <= PREMIUM_FLOOR ? 0 : PREMIUM_SCALE * (Math.exp(PREMIUM_PACE * (debt - PREMIUM_FLOOR)) - 1);

/** A taxa-base de cada título novo, em % ao ano (a base muda com a SELIC; o prêmio é o do jogo). */
export const TREASURY_BASES = { prefixed: 11.8, ipca: 6.2, selic: 0.1 } as const;

/** O prêmio conta até 6 pontos na aprovação (backend: PREMIUM_CAP). */
const APPROVAL_PREMIUM_CAP = 6;

/** Pontos de aprovação que cada ponto de prêmio tira de cada grupo; os grupos sem efeito (servidores e Bolsa Família) ficam de fora. */
export const PREMIUM_APPROVAL_WEIGHTS = [
  { group: "Investidores", weight: 2 },
  { group: "Aposentados", weight: 1 },
  { group: "Empresários", weight: 0.5 },
  { group: "Trabalhadores", weight: 0.5 },
] as const;

/** Pontos de aprovação que o prêmio tira de um grupo de peso `weight`. */
export const approvalLoss = (premium: number, weight: number) => weight * Math.min(premium, APPROVAL_PREMIUM_CAP);

/** Dívida ÷ PIB (em %) em que o termômetro termina, e a de cada degrau da régua de prêmios. */
export const TREASURY_DEBT_MAX = 120;
export const TREASURY_RUNGS = [60, 70, 80, 90, 100, 110, 120] as const;

/**
 * Linha do tempo do prêmio do Tesouro: o mercúrio vai a `debt` em `move` segundos a partir do começo do trecho.
 * Sobe a 50%, para em 60, 80 e 100%, desce a 70% e volta a 100%.
 */
export const TREASURY_TIMELINE = [
  { start: 0, step: 0, debt: 40, move: 0 },
  { start: 0.5, step: 0, debt: 50, move: 2.5 },
  { start: 3.5, step: 1, debt: 50, move: 0 },
  { start: 4, step: 1, debt: 60, move: 1 },
  { start: 5.8, step: 1, debt: 80, move: 1.1 },
  { start: 7.7, step: 1, debt: 100, move: 1.1 },
  { start: 9.5, step: 2, debt: 100, move: 0 },
  { start: 12, step: 2, debt: 70, move: 2.2 },
  { start: 15, step: 3, debt: 100, move: 1.5 },
] as const;

// Conta em dólar

/** R$ 10.000 por um ano: no CDI a 13% ou na conta em dólar, com o dólar a R$ 5,00, o juro do Fed a 5%, o IOF do câmbio de 1,1% na entrada e o IR de 15% sobre o ganho em reais. */
export const DOLLAR_ACCOUNT = {
  applied: 10_000,
  exchange: 5,
  fedRate: 0.05,
  cdiRate: 0.13,
  exchangeIof: 0.011,
  incomeTax: 0.15,
} as const;

/** Os eixos do gráfico de empate: a alta do dólar no ano e o valor em reais ao fim dele. */
export const DOLLAR_CHART = { rise: [-0.1, 0.2], value: [9200, 12_800], ticks: [10_000, 11_000, 12_000] } as const;

/** Resgate de exemplo: o valor em reais da conta quando o dólar subiu e quando caiu. */
export const DOLLAR_EXIT_VALUES = [11_000, 9500] as const;

/**
 * Os dois caminhos de R$ 10.000: o CDI paga `cdiEnd`; a conta troca por dólar, rende o juro do Fed e volta
 * a reais com o câmbio do fim do ano. `base` é o valor em reais com o dólar parado, e o dólar precisa
 * subir `breakEven` para empatar com o CDI. O IOF da entrada tira `exchangeLost` e sobe o empate.
 */
export function dollarAccountExample() {
  const { applied, exchange, fedRate, cdiRate, exchangeIof } = DOLLAR_ACCOUNT;
  const cdiEnd = applied * (1 + cdiRate);
  const dollars = applied / exchange;
  const grown = dollars * (1 + fedRate);
  const base = grown * exchange;
  const dollarsIof = (applied * (1 - exchangeIof)) / exchange;
  const grownIof = dollarsIof * (1 + fedRate);
  const baseIof = grownIof * exchange;
  return {
    cdiEnd,
    dollars,
    grown,
    base,
    breakEven: cdiEnd / base - 1,
    exchangeLost: applied * exchangeIof,
    dollarsIof,
    grownIof,
    baseIof,
    breakEvenIof: cdiEnd / baseIof - 1,
  };
}

/** Valor em reais da conta com `base` (valor com o dólar parado) e o dólar `rise` mais alto, e a diferença para o CDI. */
export function dollarOutcome(base: number, rise: number) {
  const end = base * (1 + rise);
  return { end, diff: end - dollarAccountExample().cdiEnd };
}

/** Resgate da conta em dólar: o IR é 15% do ganho em reais, e não há IR se o valor em reais caiu. */
export function dollarExit(value: number) {
  const { applied, incomeTax } = DOLLAR_ACCOUNT;
  const gain = Math.max(value - applied, 0);
  const tax = gain * incomeTax;
  return { gain, tax, cash: value - tax };
}

/** Linha do tempo com ao menos um beat: a cena sempre tem um quadro para abrir. */
function timeline<T>(first: T, ...rest: T[]): [T, ...T[]] {
  return [first, ...rest];
}

/**
 * Linha do tempo da conta em dólar. `usd`: quantas peças do caminho do dólar estão na tela (0 a 6); `cdi`: o CDI aceso;
 * `chart`: o gráfico de empate no lugar do resgate; `rise`: a alta do dólar no cursor, que chega lá em `move` segundos;
 * `found`: o empate marcado; `iof`: 1 o portão do IOF, 2 o dólar já sem os R$ 110, 3 o saldo e a linha sem o IOF, 4 a conta
 * dita com o IOF; `exit`: o resgate (1 o painel, 2 a 7 as linhas dos dois casos, uma a uma).
 */
export const DOLLAR_TIMELINE = (() => {
  const { breakEven } = dollarAccountExample();
  const at = (
    start: number,
    step: number,
    state: Partial<{
      usd: number;
      cdi: boolean;
      chart: boolean;
      rise: number;
      found: boolean;
      iof: number;
      exit: number;
      move: number;
    }>,
  ) => ({
    start,
    step,
    usd: 0,
    cdi: false,
    chart: false,
    rise: 0,
    found: false,
    iof: 0,
    exit: 0,
    move: 0,
    ...state,
  });
  const cdi = { cdi: true, usd: 6 };
  const chart = { ...cdi, chart: true };
  const tail = { ...chart, found: true, rise: breakEven };
  const exit = { ...cdi, rise: breakEven, iof: 3 };
  return timeline(
    at(0, 0, {}),
    at(0.4, 0, { usd: 1 }),
    at(0.9, 0, { usd: 2 }),
    at(1.3, 0, { usd: 3 }),
    at(1.9, 0, { usd: 4 }),
    at(2.3, 0, { usd: 5 }),
    at(3.7, 0, { usd: 6 }),
    at(5, 1, cdi),
    at(6.6, 1, chart),
    at(7.2, 1, { ...chart, rise: 0.15, move: 1.4 }),
    at(9, 1, { ...chart, rise: -0.05, move: 1 }),
    at(10.4, 1, { ...chart, rise: breakEven, move: 1 }),
    at(11.3, 1, tail),
    at(12, 2, { ...tail, iof: 1 }),
    at(13, 2, { ...tail, iof: 2 }),
    at(14, 2, { ...tail, iof: 3, move: 0.6 }),
    at(15.2, 2, { ...tail, iof: 4 }),
    at(17, 3, { ...exit, exit: 1 }),
    at(17.8, 3, { ...exit, exit: 2 }),
    at(18.8, 3, { ...exit, exit: 3 }),
    at(19.6, 3, { ...exit, exit: 4 }),
    at(20.4, 3, { ...exit, exit: 5 }),
    at(21.2, 3, { ...exit, exit: 6 }),
    at(21.8, 3, { ...exit, exit: 7 }),
  );
})();

/**
 * Linha do tempo de Onde pôr o dinheiro. `lane`: o lugar em cena (1 ações, 2 renda fixa, 3 Tesouro, 4 fundos); os de antes
 * já estão completos. `month`: o calendário do lugar em cena, que chega lá em `move` segundos; `end`: os valores de chegada.
 */
export const OPTIONS_TIMELINE = (() => {
  const at = (
    start: number,
    step: number,
    state: Partial<{ lane: number; month: number; end: boolean; move: number }>,
  ) => ({
    start,
    step,
    lane: 1,
    month: 0,
    end: false,
    move: 0,
    ...state,
  });
  type Beat = ReturnType<typeof at>;
  const lane = (number: number, step: number, from: number, run: number): [Beat, Beat, Beat] => [
    at(from, step, { lane: number }),
    at(from + 0.3, step, { lane: number, month: OPTIONS.months, move: run }),
    at(from + 0.5 + run, step, { lane: number, month: OPTIONS.months, end: true }),
  ];
  return timeline(...lane(1, 0, 0, 3), ...lane(2, 1, 4.2, 3), ...lane(3, 2, 8.4, 3.4), ...lane(4, 3, 12.8, 3));
})();

/** O retorno de cada ano dos dois ativos e o valor de cada um (R$ 10.000 de partida). */
export const RISK_PATHS = { steady: growth(RISK_RETURNS.steady), bumpy: growth(RISK_RETURNS.bumpy) };

/**
 * Linha do tempo de Risco e retorno. `a` e `b`: até que ano a linha de cada ativo está desenhada (chega lá em `move`
 * segundos); `note`: o selo do momento (1 o B à frente, 2 a queda e o saque, 3 a chegada).
 */
export const RISK_TIMELINE = (() => {
  const at = (start: number, step: number, state: Partial<{ a: number; b: number; note: number; move: number }>) => ({
    start,
    step,
    a: 0,
    b: 0,
    note: 0,
    move: 0,
    ...state,
  });
  const years = RISK_RETURNS.steady.length;
  return timeline(
    at(0, 0, {}),
    at(0.4, 0, { a: years, move: 2.4 }),
    at(3, 1, { a: years }),
    at(3.3, 1, { a: years, b: 2, move: 2.6 }),
    at(6.2, 1, { a: years, b: 2, note: 1 }),
    at(7, 2, { a: years, b: 3, move: 1.6 }),
    at(8.8, 2, { a: years, b: 3, note: 2 }),
    at(11, 3, { a: years, b: years, move: 3 }),
    at(14.2, 3, { a: years, b: years, note: 3 }),
  );
})();

/**
 * Linha do tempo de Diversificação. `left`: a ação única (1 inteira, 2 depois da queda); `piles`: as cinco ações em
 * cena; `changed`: quantas já mudaram, na ordem das pilhas; `compare`: 1 as barras, 2 a conta da perda.
 */
export const DIVERSIFICATION_TIMELINE = (() => {
  const at = (
    start: number,
    step: number,
    state: Partial<{ left: number; piles: boolean; changed: number; compare: number }>,
  ) => ({ start, step, left: 0, piles: false, changed: 0, compare: 0, ...state });
  const fall = { left: 2 };
  const piles = { ...fall, piles: true };
  return timeline(
    at(0, 0, {}),
    at(0.3, 0, { left: 1 }),
    at(2, 0, fall),
    at(3.5, 1, piles),
    at(5.2, 1, { ...piles, changed: 1 }),
    at(7, 2, { ...piles, changed: 2 }),
    at(8.2, 2, { ...piles, changed: 3 }),
    at(9.2, 2, { ...piles, changed: 4 }),
    at(10.2, 2, { ...piles, changed: 5 }),
    at(11, 3, { ...piles, changed: 5, compare: 1 }),
    at(12.4, 3, { ...piles, changed: 5, compare: 2 }),
  );
})();

/**
 * Linha do tempo de Inflação e retorno real. `saldo` e `price`: o valor do saldo e da compra, que chegam lá em `move`
 * segundos junto do calendário de 12 meses (`month`); `grid`: os 100 quadrados da compra (1 com 5%, 2 com 8%);
 * `result`: a conta do retorno real.
 */
export const REAL_TIMELINE = (() => {
  const priceEnd = REAL.start * (1 + REAL.inflation);
  const lowEnd = REAL.start * (1 + REAL.low);
  const highEnd = REAL.start * (1 + REAL.high);
  const at = (
    start: number,
    step: number,
    state: Partial<{ saldo: number; price: number; month: number; grid: number; result: boolean; move: number }>,
  ) => ({
    start,
    step,
    saldo: REAL.start,
    price: REAL.start,
    month: 0,
    grid: 0,
    result: false,
    move: 0,
    ...state,
  });
  const low = { saldo: lowEnd, price: priceEnd, month: 12 };
  return timeline(
    at(0, 0, {}),
    at(0.4, 0, { saldo: lowEnd, month: 12, move: 2.8 }),
    at(3.5, 1, { saldo: lowEnd }),
    at(3.9, 1, { saldo: lowEnd, price: priceEnd, month: 12, move: 2.8 }),
    at(7, 2, { ...low, grid: 1 }),
    at(8.8, 2, { ...low, grid: 1, result: true }),
    at(11, 3, { price: priceEnd }),
    at(11.4, 3, { saldo: highEnd, price: priceEnd, month: 12, move: 2.6 }),
    at(14.2, 3, { saldo: highEnd, price: priceEnd, month: 12, grid: 2 }),
    at(15, 3, { saldo: highEnd, price: priceEnd, month: 12, grid: 2, result: true }),
  );
})();

/**
 * Linha do tempo de Liquidez e prazo. `month`: o calendário (0 a 24); `rates`: 1 as taxas diárias, 2 a nota da diferença;
 * `bill`: a conta de R$ 3.000 (1 chegou, 2 o caixa ficou negativo); `paid`: o CDB diário pagou a conta; `overdraft`: meses
 * de cheque especial. Cada valor chega lá em `move` segundos.
 */
export const LIQUIDITY_TIMELINE = (() => {
  const at = (
    start: number,
    step: number,
    state: Partial<{ month: number; rates: number; bill: number; paid: boolean; overdraft: number; move: number }>,
  ) => ({ start, step, month: 0, rates: 0, bill: 0, paid: false, overdraft: 0, move: 0, ...state });
  const { months, needMonth } = LIQUIDITY;
  const back = { month: needMonth, rates: 2 };
  const paid = { ...back, bill: 1, paid: true };
  return timeline(
    at(0, 0, {}),
    at(1.4, 0, { rates: 1 }),
    at(3.5, 1, { rates: 2 }),
    at(4.2, 1, { rates: 2, month: months, move: 3.6 }),
    at(8, 2, { ...back, move: 1 }),
    at(9.4, 2, { ...back, bill: 1 }),
    at(10.6, 2, paid),
    at(11.6, 2, { ...paid, bill: 2 }),
    at(12.5, 3, { ...paid, bill: 2 }),
    at(13, 3, { ...paid, bill: 2, month: needMonth + 2, overdraft: 2, move: 3 }),
  );
})();

/**
 * Linha do tempo de A previsão da meta. `road`: até onde a barra da meta enche (fração); `hist`: o último ano de patrimônio;
 * `stairs`: os 12 ganhos mensais; `bracket`: a soma deles; `l1`, `l2` e `l3`: as previsões a R$ 10.000, R$ 12.000 e R$ 8.000
 * por mês, desenhadas em `move` segundos.
 */
export const GOAL_TIMELINE = (() => {
  const at = (
    start: number,
    step: number,
    state: Partial<{
      road: number;
      hist: boolean;
      stairs: boolean;
      bracket: boolean;
      l1: boolean;
      l2: boolean;
      l3: boolean;
      move: number;
    }>,
  ) => ({
    start,
    step,
    road: 0,
    hist: false,
    stairs: false,
    bracket: false,
    l1: false,
    l2: false,
    l3: false,
    move: 0,
    ...state,
  });
  const road = Math.floor((GOAL.worth / GOAL.target) * 100) / 100;
  const year = { road, hist: true, stairs: true, bracket: true };
  return timeline(
    at(0, 0, {}),
    at(0.4, 0, { road, move: 2 }),
    at(4, 1, { road }),
    at(4.3, 1, { road, hist: true, move: 1.5 }),
    at(6.2, 1, { road, hist: true, stairs: true }),
    at(7.4, 1, year),
    at(8, 2, year),
    at(8.3, 2, { ...year, l1: true, move: 2.6 }),
    at(11.9, 2, { ...year, l1: true, l2: true, move: 1.3 }),
    at(13.5, 2, { ...year, l1: true, l2: true, l3: true, move: 1.5 }),
  );
})();

// Selic, Prefixado e IPCA+

/** Os três títulos num ano de exemplo: a taxa do Prefixado travada, o spread do IPCA+, o do Selic e a taxa de hoje (base mais prêmio). */
export const TREASURY_BONDS = {
  fixedRate: 12.92,
  ipcaSpread: 9.45,
  selicSpread: 0.1,
  todayBase: 11.18,
  todayPremium: 2.34,
} as const;

/** A SELIC e o IPCA, em % ao ano, no mês 0 a 12 do ano de exemplo: sobem, caem e voltam ao de hoje (11,25% e 4,60%). */
const BOND_KEYS = {
  months: [0, 4, 8, 12],
  selic: [11.25, 13, 10, 11.25],
  ipca: [4.6, 6.5, 3, 4.6],
} as const;

/** Interpolação suave (cosseno) entre os pontos do ano de exemplo. */
function smoothAt(values: readonly number[], month: number) {
  const { months } = BOND_KEYS;
  const clamped = Math.min(Math.max(month, 0), 12);
  const segment = Math.min(Math.floor(clamped / 4), months.length - 2);
  const from = months[segment] ?? 0;
  const progress = (clamped - from) / ((months[segment + 1] ?? 12) - from);
  const eased = (1 - Math.cos(Math.PI * progress)) / 2;
  const start = values[segment] ?? 0;
  return start + ((values[segment + 1] ?? start) - start) * eased;
}

export const selicAt = (month: number) => smoothAt(BOND_KEYS.selic, month);
export const ipcaAt = (month: number) => smoothAt(BOND_KEYS.ipca, month);

/** A taxa ao ano do IPCA+ com o IPCA de `ipca` (% ao ano): a inflação composta com o spread. */
export const ipcaPlusRate = (ipca: number) => ((1 + ipca / 100) * (1 + TREASURY_BONDS.ipcaSpread / 100) - 1) * 100;

/** As três taxas do Equivale hoje, na mesma régua, com a SELIC e o IPCA de hoje. */
export function treasuryEquivalents() {
  return {
    selic: selicAt(0) + TREASURY_BONDS.selicSpread,
    fixed: TREASURY_BONDS.fixedRate,
    ipca: ipcaPlusRate(ipcaAt(0)),
  };
}

/** A taxa de um Prefixado novo hoje: a base, que segue juros e inflação, mais o prêmio de risco do país. */
export const todayFixedRate = () => TREASURY_BONDS.todayBase + TREASURY_BONDS.todayPremium;

/** A régua do Equivale hoje, em % ao ano. */
export const TREASURY_RULER = { min: 10, max: 16 } as const;

/**
 * Linha do tempo dos títulos. Cada título roda o seu ano de 12 meses num trecho só: `months` é o mês a que cada lane
 * (Selic, Prefixado, IPCA+) chega e a linha anda até ele, em ritmo constante, em `move` segundos. `focus` é a lane acesa
 * ("all" acende as três, "compare" deixa só o Prefixado);
 * `ruler`: quantos marcadores do Equivale hoje já caíram (0 a 3); `compare`: as peças da comparação do passo 4 (0 a 4).
 */
export const TREASURY_BONDS_TIMELINE = (() => {
  type Lane = "selic" | "fixed" | "ipca" | "all" | "compare";
  const at = (
    start: number,
    step: number,
    focus: Lane,
    months: readonly [number, number, number],
    extra: Partial<{ move: number; ruler: number; compare: number }> = {},
  ) => ({ start, step, focus, months, move: 0, ruler: 0, compare: 0, ...extra });
  const done: [number, number, number] = [12, 12, 12];
  return timeline(
    at(0, 0, "selic", [0, 0, 0]),
    at(0.8, 0, "selic", [12, 0, 0], { move: 3.8 }),
    at(5.5, 1, "fixed", [12, 0, 0]),
    at(6.2, 1, "fixed", [12, 12, 0], { move: 4.2 }),
    at(11.5, 2, "ipca", [12, 12, 0]),
    at(12.2, 2, "ipca", [12, 12, 12], { move: 3.2 }),
    at(15.8, 2, "all", done),
    at(16.1, 2, "all", done, { ruler: 1 }),
    at(16.45, 2, "all", done, { ruler: 2 }),
    at(16.8, 2, "all", done, { ruler: 3 }),
    at(18, 3, "compare", done, { ruler: 3 }),
    at(18.4, 3, "compare", done, { compare: 1 }),
    at(19.2, 3, "compare", done, { compare: 2 }),
    at(20.2, 3, "compare", done, { compare: 3 }),
    at(21.3, 3, "compare", done, { compare: 4 }),
  );
})();

// Marcação a mercado, cena animada

/** O valor pela curva e o preço de mercado do título no ano `year` (fracionário) do exemplo: o preço é o vencimento descontado à taxa de hoje. */
export function markToMarketAt(year: number) {
  const { start, term, rate, marketRate } = MARK_TO_MARKET;
  const maturity = start * (1 + rate) ** term;
  return {
    curve: start * (1 + rate) ** year,
    market: maturity / (1 + marketRate) ** (term - year),
  };
}

/** Despesa de R$ 3.000 sem caixa com a cobertura ligada: vende a liquidez diária, o Tesouro Selic e, por último, o Prefixado, que vende com perda. */
export const MARK_COVER = { expense: 3000, daily: 1200, selic: 800, fixed: 1000 } as const;

/** Perda de vender `MARK_COVER.fixed` de Prefixado a preço de mercado em vez do valor pela curva. */
export function markCoverLoss() {
  const { elapsed } = MARK_TO_MARKET;
  const { curve, market } = markToMarketAt(elapsed);
  return (MARK_COVER.fixed * curve) / market - MARK_COVER.fixed;
}

/**
 * Linha do tempo da marcação. `year` é o dia de hoje no gráfico, que anda até ele em `move` segundos, acelerando e freando; `now`: a linha de hoje;
 * `proj`: a projeção da curva até o vencimento; `maturity`: o ponto do vencimento; `back`: até que ano o preço de mercado
 * já foi descontado de trás para a frente (5 = ainda não); `comparison`: as caixas do passo 2 (0 a 2); `why`: o texto
 * da conta de mercado; `market` e `markdown`: as células e o colchete de preço e de marcação; `cards`: as peças do passo 3
 * (0 a 2) e `rows` as linhas da cobertura (0 a 3); `wait`: o aviso do Tesouro Selic no passo 4.
 */
export const MARK_TIMELINE = (() => {
  const at = (
    start: number,
    step: number,
    state: Partial<{
      year: number;
      move: number;
      now: boolean;
      proj: boolean;
      maturity: boolean;
      back: number;
      comparison: number;
      why: boolean;
      market: boolean;
      markdown: boolean;
      cards: number;
      rows: number;
      wait: boolean;
    }>,
  ) => ({
    start,
    step,
    year: 0,
    move: 0,
    now: false,
    proj: false,
    maturity: false,
    back: 5,
    comparison: 0,
    why: false,
    market: false,
    markdown: false,
    cards: 0,
    rows: 0,
    wait: false,
    ...state,
  });
  const { elapsed, term } = MARK_TO_MARKET;
  const reached = { year: elapsed, now: true, proj: true, maturity: true };
  const priced = { ...reached, back: elapsed, comparison: 2, why: true, market: true };
  const marked = { ...priced, markdown: true };
  return timeline(
    at(0, 0, {}),
    at(0.6, 0, { year: elapsed, move: 2 }),
    at(2.6, 0, { year: elapsed, now: true }),
    at(2.8, 0, { year: elapsed, now: true, proj: true, move: 1.4 }),
    at(4.2, 0, reached),
    at(5.5, 1, reached),
    at(5.9, 1, { ...reached, comparison: 1 }),
    at(6.5, 1, { ...reached, comparison: 2 }),
    at(7.6, 1, { ...reached, comparison: 2, back: elapsed, move: 2 }),
    at(9.6, 1, priced),
    at(12, 2, priced),
    at(12.3, 2, marked),
    at(13.2, 2, { ...marked, cards: 1 }),
    at(14.4, 2, { ...marked, cards: 2 }),
    at(15, 2, { ...marked, cards: 2, rows: 1 }),
    at(15.6, 2, { ...marked, cards: 2, rows: 2 }),
    at(16.4, 2, { ...marked, cards: 2, rows: 3 }),
    at(18.5, 3, marked),
    at(19, 3, { ...marked, year: term, move: 4 }),
    at(23.6, 3, { ...marked, year: term, wait: true }),
  );
})();

// Trilha Renda variável: linhas do tempo das cenas

type Cue<S> = readonly [start: number, step: number, change?: Partial<S> & { move?: number }];

/**
 * Linha do tempo em que cada trecho diz só o que muda: o resto continua como estava. `move` são os
 * segundos do movimento que o trecho dispara e vale só para ele.
 */
function storyline<S extends object>(initial: S, ...cues: [Cue<S>, ...Cue<S>[]]) {
  let state: S = initial;
  const frames = cues.map(([start, step, change]) => {
    const changes: Partial<S> & { move?: number } = change ?? {};
    const { move = 0, ...rest } = changes;
    state = { ...state, ...rest };
    return { ...state, start, step, move };
  });
  const [first, ...rest] = frames;
  return timeline(first!, ...rest);
}

/** Preço médio. `lot1` e `lot2`: a compra em cena; `merge`: a fatia de cima desce até as duas alturas se igualarem. */
export const AVERAGE_TIMELINE = storyline(
  { lot1: 0, lot2: 0, merging: false, merge: 0, notes: 0, sale: 0, gain: 0 },
  [0, 0],
  [0.3, 0, { lot1: 1, move: 1.2 }],
  [3, 1],
  [3.3, 1, { lot2: 1, move: 1.3 }],
  [7, 2, { merging: true }],
  [7.3, 2, { merge: 1, move: 1.6 }],
  [9.1, 2, { notes: 1 }],
  [9.8, 2, { notes: 2 }],
  [10.5, 3],
  [10.8, 3, { sale: 1, move: 0.8 }],
  [11.8, 3, { gain: 1, move: 1.2 }],
);

/** Ordem com gatilho: preço médio de compra e o gatilho da venda. */
export const STOP_EXAMPLE = { size: 100, buy: 20, trigger: 18, floor: 15 } as const;

/** Pregões do exemplo do gatilho: [abertura, máxima, mínima, fechamento]. */
export const STOP_CANDLES = [
  [19.8, 20.3, 19.6, 20],
  [20, 20.6, 19.7, 20.4],
  [20.4, 20.5, 19.5, 19.6],
  [19.6, 19.8, 18.9, 19.1],
  [19.1, 19.4, 18.4, 18.9],
  [18.9, 19.7, 18.8, 19.5],
  [19.5, 19.6, 18.9, 19],
  [19, 19.1, 17.8, 18.6],
  [18.6, 18.7, 17.4, 17.6],
  [17.6, 17.8, 16.6, 16.8],
  [16.8, 17, 16, 16.2],
  [16.2, 16.4, 15.3, 15.5],
  [15.5, 15.7, 14.8, 15],
] as const;
/** Índice do pregão que dispara a ordem. */
export const STOP_TRIGGER_DAY = 7;
/** Caminho do preço dentro do pregão do disparo: fração do tempo e preço. */
export const STOP_PATH = [
  [0, 19],
  [0.15, 19.1],
  [0.65, 17.8],
  [1, 18.6],
] as const;

/** `day`: pregões fechados em cena; `live`: quanto do pregão do disparo já passou; `ghost`: pregões sem o gatilho. */
export const STOP_TIMELINE = storyline(
  {
    day: 1,
    live: 0,
    ghost: 0,
    mode: false,
    line: false,
    ticket: false,
    loss: false,
    low: false,
    touched: false,
    sold: false,
    saved: false,
  },
  [0, 0],
  [1.2, 0, { mode: true }],
  [1.6, 0, { line: true }],
  [2.4, 0, { ticket: true }],
  [3, 0, { loss: true }],
  [4.5, 1, { loss: false }],
  [4.8, 1, { day: 5, move: 2.9 }],
  [7.7, 1, { low: true, day: 7, move: 1.4 }],
  [9.5, 2, { low: false }],
  [9.9, 2, { live: 1, move: 3 }],
  [11.6, 2, { touched: true }],
  [12.6, 2, { sold: true }],
  [15, 3, { touched: false }],
  [15.5, 3, { ghost: 5, move: 3 }],
  [19.6, 3, { saved: true }],
);

/** Alvo e proteção: as duas saídas em % sobre o preço médio e o preço de hoje. */
export const TARGET_EXAMPLE = { size: 100, average: 20, today: 20.6, target: 0.1, protection: 0.05 } as const;

/** Preço de uma saída em % sobre um preço de referência; negativo na proteção. */
export const exitPrice = (percent: number, base: number = TARGET_EXAMPLE.average) => base * (1 + percent);

export const TARGET_HISTORY = [20.1, 19.9, 20.3, 20, 20.5, 20.2, 20.4, 20.8, 20.6] as const;
export const TARGET_RISE = [20.6, 20.9, 21.2, 21, 21.5, 21.8, 22] as const;
export const TARGET_FALL = [20.6, 20.3, 19.9, 20.1, 19.6, 19.3, 19] as const;

export const TARGET_TIMELINE = storyline(
  {
    hist: 0,
    up: 0,
    down: 0,
    today: false,
    mode: false,
    gain: false,
    targetLine: false,
    targetTicket: false,
    onToday: false,
    loss: false,
    stopLine: false,
    stopTicket: false,
    pair: false,
    hit: false,
    broken: false,
    canceled: false,
    fell: false,
  },
  [0, 0],
  [0.3, 0, { hist: 8, move: 1.9 }],
  [2.3, 0, { today: true }],
  [2.9, 0, { mode: true }],
  [4, 1],
  [4.4, 1, { gain: true }],
  [5.2, 1, { targetLine: true }],
  [5.8, 1, { targetTicket: true }],
  [6.8, 1, { onToday: true }],
  [9, 2, { onToday: false }],
  [9.4, 2, { loss: true }],
  [10, 2, { stopLine: true }],
  [10.6, 2, { stopTicket: true }],
  [11.8, 2, { pair: true }],
  [14, 3, { gain: false, loss: false }],
  [14.4, 3, { up: 6, move: 3 }],
  [17.4, 3, { hit: true }],
  [17.9, 3, { broken: true }],
  [18.1, 3, { canceled: true }],
  [18.8, 3, { down: 6, move: 1.6 }],
  [20.6, 3, { fell: true }],
);

/** `rise` e `pullback`: índice do pregão em cena; `lines`: quantos níveis já correram (0% e 100%, 23,6%, 38,2%, 50%, 61,8%). */
export const FIB_TIMELINE = storyline(
  {
    rise: 0,
    pullback: 0,
    failure: 0,
    clicks: 0,
    lines: 0,
    math: false,
    held: false,
    marked: false,
    stopped: false,
    faded: false,
    warned: false,
  },
  [0, 0],
  [0.2, 0, { rise: 20, move: 2 }],
  [2.4, 0, { clicks: 1 }],
  [3.1, 0, { clicks: 2 }],
  [4, 1],
  [4.3, 1, { lines: 1 }],
  [4.7, 1, { lines: 2, math: true }],
  [5.6, 1, { lines: 3 }],
  [6.1, 1, { lines: 4 }],
  [6.8, 1, { lines: 5 }],
  [8, 2, { math: false }],
  [8.2, 2, { pullback: FIB_BOTTOM, move: 1.4 }],
  [9.6, 2, { held: true, marked: true }],
  [10.2, 2, { pullback: 12, move: 1.2 }],
  [11.4, 2, { stopped: true }],
  [12, 3, { stopped: false, marked: false }],
  [12.2, 3, { faded: true }],
  [12.4, 3, { failure: 6, move: 2.2 }],
  [14.8, 3, { warned: true }],
);

/** Pregões do exemplo da chamada de margem, do dia da compra ao fechamento que dispara; `MARGIN_SALE` é a abertura seguinte. */
export const MARGIN_CLOSES = [40, 39.2, 37.5, 36.1, 34, 32.4, 31, 29.6, 28] as const;
export const MARGIN_SALE = 27;

/** `day`: índice de `MARGIN_CLOSES`; `open`: quanto da abertura seguinte já passou. */
export const MARGIN_TIMELINE = storyline(
  {
    bar: 0,
    day: 0,
    open: 0,
    shrunk: false,
    call: false,
    zone: false,
    closed: false,
    sold: false,
    split: false,
    left: false,
  },
  [0, 0],
  [1, 0, { bar: 1, move: 1 }],
  [4.5, 1],
  [4.9, 1, { day: 6, move: 3.2 }],
  [8.3, 1, { shrunk: true }],
  [10, 2, { shrunk: false }],
  [10.3, 2, { call: true }],
  [11.2, 2, { zone: true }],
  [11.8, 2, { day: 8, move: 1.8 }],
  [13.8, 2, { closed: true }],
  [16.5, 3, { closed: false }],
  [16.9, 3, { open: 1, move: 0.8 }],
  [17.7, 3, { sold: true }],
  [18.5, 3, { split: true }],
  [20, 3, { left: true }],
);

/** Velas do tópico de padrão: [abertura, máxima, mínima, fechamento]. */
export const PATTERN_FALL = [
  [28.6, 28.8, 28, 28.2],
  [28.2, 28.4, 27.4, 27.6],
  [27.6, 27.9, 27.1, 27.3],
  [27.3, 27.4, 26.4, 26.6],
  [26.6, 26.9, 26, 26.2],
  [26.2, 26.3, 25.4, 25.6],
  [25.6, 25.8, 24.95, 25.1],
] as const;
export const PATTERN_RISE = [
  [22.8, 23.3, 22.6, 23.1],
  [23.1, 23.6, 23, 23.4],
  [23.4, 24, 23.3, 23.8],
  [23.8, 24.1, 23.6, 24],
  [24, 24.5, 23.9, 24.3],
  [24.3, 24.7, 24.2, 24.5],
  [24.5, 24.9, 24.4, 24.7],
] as const;
export const PATTERN_NEXT = [
  [25, 25.9, 24.9, 25.7],
  [25.7, 26.2, 25.3, 25.5],
  [25.5, 26.6, 25.4, 26.4],
  [26.4, 27.2, 26.2, 27],
  [27, 27.8, 26.8, 27.6],
] as const;
/** Placar ilustrativo do card do padrão. */
export const PATTERN_SCORE = { hits: 4, total: 9 } as const;

/** `draw`: quanto do pregão do martelo já passou; `shrink`: a vela grande indo para o gráfico; `morph`: a queda virando alta. */
export const PATTERN_TIMELINE = storyline(
  {
    draw: 0,
    shrink: 0,
    fall: 0,
    next: 0,
    morph: 0,
    anatomy: false,
    green: false,
    measures: false,
    sellers: false,
    buyers: false,
    hammer: false,
    hit: false,
    hanged: false,
    card: false,
  },
  [0, 0],
  [0.6, 0, { draw: 1, move: 3 }],
  [4.2, 0, { anatomy: true }],
  [4.7, 0, { green: true }],
  [6, 1, { anatomy: false, green: false }],
  [6.1, 1, { shrink: 1, move: 1.2 }],
  [7.1, 1, { fall: 7, move: 0.9 }],
  [9, 1, { measures: true }],
  [9.6, 1, { sellers: true }],
  [10.2, 1, { buyers: true }],
  [10.8, 1, { hammer: true }],
  [11.5, 2, { measures: false, sellers: false, buyers: false, hammer: false }],
  [12, 2, { next: 5, move: 3.3 }],
  [15.5, 2, { hit: true }],
  [16, 3, { hit: false }],
  [16.3, 3, { morph: 1, move: 1.2 }],
  [17.8, 3, { hanged: true }],
  [18.9, 3, { card: true }],
);

/** Proventos: R$ 1,40 por ação em 12 meses, em quatro pagamentos; `drop` é o preço do "e se caísse". */
export const DIVIDEND_EXAMPLE = {
  size: 100,
  average: 24.1,
  price: 29.85,
  drop: 20,
  perShare: 1.4,
  /** Índices dos meses que pagam: março, junho, setembro e dezembro. */
  payMonths: [2, 5, 8, 11],
} as const;
export const DIVIDEND_PRICES = [27.2, 27.8, 28.6, 28.1, 27.4, 28, 28.9, 29.4, 28.7, 29.2, 29.6, 30.1, 29.85] as const;

/** `month`: meses do ano em cena; `dy` e `yoc`: quanto de cada barra subiu; `quote`: o preço da barra do DY. */
export const DIVIDEND_TIMELINE = storyline<{
  month: number;
  dy: number;
  yoc: number;
  quote: number;
  chips: boolean;
  yield: boolean;
  dropped: boolean;
  onCost: boolean;
  exempt: boolean;
  reinvest: boolean;
}>(
  {
    month: 0,
    dy: 0,
    yoc: 0,
    quote: DIVIDEND_EXAMPLE.price,
    chips: true,
    yield: false,
    dropped: false,
    onCost: false,
    exempt: false,
    reinvest: false,
  },
  [0, 0],
  [0.4, 0, { month: 12, move: 5 }],
  [6, 1, { chips: false }],
  [6.4, 1, { dy: 1, move: 0.8 }],
  [7.6, 1, { yield: true }],
  [8.6, 1, { quote: DIVIDEND_EXAMPLE.drop, move: 0.6 }],
  [9.4, 1, { dropped: true }],
  [10.2, 1, { quote: DIVIDEND_EXAMPLE.price, move: 0.6 }],
  [11, 2, { yield: false, dropped: false }],
  [11.4, 2, { yoc: 1, move: 0.8 }],
  [12.4, 2, { onCost: true }],
  [16, 3, { onCost: false }],
  [16.6, 3, { exempt: true }],
  [18.4, 3, { reinvest: true }],
);

const WEEKDAYS = ["dom", "seg", "ter", "qua", "qui", "sex", "sáb"] as const;

/** Os `count` pregões a partir de `start` ("2026-03-02"), pulando fins de semana, como "seg, 02/03". */
export function tradingDayLabels(start: string, count: number) {
  const date = parseLocalDate(start);
  const labels: string[] = [];
  while (labels.length < count) {
    const weekday = date.getDay();
    if (weekday !== 0 && weekday !== 6) {
      const iso = `${date.getFullYear()}-${date.getMonth() + 1}-${date.getDate()}`;
      labels.push(`${WEEKDAYS[weekday]}, ${displayNumericDayMonth(iso)}`);
    }
    date.setDate(date.getDate() + 1);
  }
  return labels;
}

/** A vela de um pregão em andamento: `path` são pares de fração do pregão e preço, e `time` é quanto já passou. */
export function barAt(path: readonly (readonly [number, number])[], time: number) {
  const open = path[0]?.[1] ?? 0;
  let close = open;
  let high = open;
  let low = open;
  for (let index = 1; index < path.length; index += 1) {
    const [from, start] = path[index - 1]!;
    const [to, end] = path[index]!;
    if (time <= from) break;
    close = start + (end - start) * Math.min(1, (time - from) / (to - from));
    high = Math.max(high, close);
    low = Math.min(low, close);
  }
  return { open, high, low, close };
}

// Crédito

/** O empréstimo do exemplo: R$ 50.000 com a Selic a 10% e nota A; a segunda taxa de renda fixa é a que puxa o piso para cima. */
export const LOAN_RATE = {
  principal: 50_000,
  selic: 0.1,
  spread: 0.05,
  floorMargin: 0.005,
  fixedIncome: 0.12,
  richFixedIncome: 0.155,
  term: 24,
  longTerm: 48,
} as const;

const cents = (value: number) => Math.round(value * 100) / 100;

/** A taxa mensal equivalente à anual. */
const monthlyRate = (annual: number) => (1 + annual) ** (1 / 12) - 1;

/** O juro do empréstimo: a Selic mais o acréscimo da nota, com a renda fixa mais cara do dia mais 0,5 ponto como piso. */
export const loanAnnualRate = (fixedIncome: number) =>
  Math.max(LOAN_RATE.selic + LOAN_RATE.spread, fixedIncome + LOAN_RATE.floorMargin);

/** A Tabela Price: parcela fixa, juro sobre o que falta e o resto da parcela abatendo a dívida. `balance[n]` é a dívida depois de n parcelas. */
export function priceSchedule(principal: number, annual: number, term: number) {
  const rate = monthlyRate(annual);
  const installment = cents((principal * rate) / (1 - (1 + rate) ** -term));
  const interest: number[] = [];
  const amortization: number[] = [];
  const balance: number[] = [principal];
  let owed = principal;
  let paid = 0;
  for (let number = 1; number <= term; number += 1) {
    const charge = owed * rate;
    const payment = number === term ? owed + charge : installment;
    interest.push(charge);
    amortization.push(payment - charge);
    owed += charge - payment;
    paid += cents(payment);
    balance.push(Math.max(0, owed));
  }
  return { installment, interest, amortization, balance, totalInterest: cents(paid - principal) };
}

/**
 * Linha do tempo do juro do empréstimo. `floor`: a linha da renda fixa entrou na conta; `rich`: o título caro está no dia;
 * `lifted`: o juro subiu até o piso; `interest`: o juro do 1º mês em cena; `cursor`: até qual parcela o calendário andou;
 * `long`: quantas parcelas de 48 vezes apareceram. Cada valor chega lá em `move` segundos.
 */
export const LOAN_RATE_TIMELINE = (() => {
  const at = (
    start: number,
    step: number,
    state: Partial<{
      outline: boolean;
      rate: boolean;
      interest: boolean;
      floor: boolean;
      rich: boolean;
      lifted: boolean;
      cursor: number;
      compare: boolean;
      long: number;
      badge: "higher" | "shrinking" | "double" | "none";
      move: number;
    }>,
  ) => ({
    start,
    step,
    outline: true,
    rate: true,
    interest: true,
    floor: false,
    rich: false,
    lifted: false,
    cursor: 0,
    compare: false,
    long: 0,
    badge: "none" as const,
    move: 0,
    ...state,
  });
  const { term, longTerm } = LOAN_RATE;
  const floor = { floor: true };
  const done = { floor: true, cursor: term };
  return timeline(
    at(0, 0, { outline: false, rate: false, interest: false }),
    at(0.3, 0, { rate: false, interest: false }),
    at(0.7, 0, { interest: false, move: 0.9 }),
    at(2.5, 0, { move: 0.8 }),
    at(5, 1, floor),
    at(7.4, 1, { ...floor, rich: true, move: 1 }),
    at(8.4, 1, { ...floor, rich: true, lifted: true, move: 0.7 }),
    at(9.1, 1, { ...floor, rich: true, lifted: true, badge: "higher" }),
    at(10.5, 2, { ...floor, move: 0.5 }),
    at(11, 2, { ...floor, cursor: 1, move: 0.6 }),
    at(11.9, 2, { ...floor, cursor: 2, move: 1.5 }),
    at(13.4, 2, { ...floor, cursor: term, move: 4.2 }),
    at(15.4, 2, { ...done, badge: "shrinking", move: 2.2 }),
    at(19.5, 3, { ...done, compare: true }),
    at(20.9, 3, { ...done, compare: true, long: longTerm, move: 4 }),
    at(25.2, 3, { ...done, compare: true, long: longTerm, badge: "double" }),
  );
})();

/** O consignado do exemplo: assinado em 10 de março com a Selic a 10%; a Selic de cada mês sobe depois disso. */
export const PAYROLL = {
  salary: 6_000,
  margin: 0.35,
  principal: 20_000,
  term: 24,
  spread: 0.02,
  months: ["mar", "abr", "mai", "jun", "jul", "ago", "set", "out"],
  /** Carência de 30 dias: a primeira parcela sai na virada de maio. */
  firstMonth: 2,
  selic: [10, 10, 11, 11, 12, 12, 13, 14],
} as const;

export function payrollExample() {
  const { salary, margin, principal, term, spread, selic } = PAYROLL;
  const signedRate = selic[0] / 100 + spread;
  const laterRate = (selic.at(-1) ?? 0) / 100 + spread;
  const limit = salary * margin;
  const { installment } = priceSchedule(principal, signedRate, term);
  return {
    limit,
    installment,
    free: limit - Math.round(installment),
    signedRate,
    laterRate,
    laterInstallment: priceSchedule(principal, laterRate, term).installment,
  };
}

/**
 * Linha do tempo do consignado. `salary`: o salário na folha; `margin`: a faixa de 35% riscada; `loan`: o bloco da parcela na
 * faixa; `month`: o mês do calendário (índice de `PAYROLL.months`); `signed`: o contrato assinado, com a linha das parcelas na
 * tabela; `deducted`: a parcela saiu do contracheque; `rates`: as linhas de Selic e do seu juro; `rate`: a célula do juro (0 o
 * número, 1 a conta, 2 travado); `later`: o juro de quem assina depois.
 */
export const PAYROLL_TIMELINE = (() => {
  const at = (
    start: number,
    step: number,
    state: Partial<{
      salary: boolean;
      margin: boolean;
      loan: boolean;
      signed: boolean;
      month: number;
      deducted: boolean;
      rates: boolean;
      rate: 0 | 1 | 2;
      later: boolean;
      move: number;
    }>,
  ) => ({
    start,
    step,
    salary: true,
    margin: true,
    loan: false,
    signed: false,
    month: 0,
    deducted: false,
    rates: false,
    rate: 0 as const,
    later: false,
    move: 0,
    ...state,
  });
  const fitted = { loan: true };
  const walking = { ...fitted, signed: true };
  const paying = { ...walking, deducted: true };
  const last = PAYROLL.months.length - 1;
  return timeline(
    at(0, 0, { salary: false, margin: false }),
    at(0.3, 0, { margin: false, move: 1 }),
    at(2, 0, {}),
    at(4.5, 1, {}),
    at(5.9, 1, fitted),
    at(9, 2, fitted),
    at(9.4, 2, { ...fitted, signed: true }),
    at(9.5, 2, { ...walking, month: 1, move: 0.8 }),
    at(11, 2, { ...walking, month: PAYROLL.firstMonth, move: 0.8 }),
    at(11.3, 2, { ...paying, month: PAYROLL.firstMonth }),
    at(12.8, 2, { ...paying, month: last, move: 2.5 }),
    at(16.5, 3, { ...walking }),
    at(17, 3, { ...walking, rate: 1 }),
    at(17.9, 3, { ...walking, rate: 2 }),
    at(18.9, 3, { ...paying, rate: 2, rates: true, month: last, move: 3.2 }),
    at(22.6, 3, { ...paying, rate: 2, rates: true, month: last, later: true }),
  );
})();

/** O atraso do exemplo: a parcela de R$ 2.000 vence numa terça, 10 de março, e o mesmo valor entra no cheque especial. */
export const LATE_PAYMENT = {
  amount: 2_000,
  fee: 0.02,
  interestPerMonth: 0.01,
  due: "2026-03-10",
  days: 90,
  selic: 0.1,
  overdraftSpread: 0.0702,
  score: 85,
  penalty: 10,
  spreadBefore: 0.04,
  spreadAfter: 0.05,
} as const;

/** O dia `day`, contado em dias corridos a partir do vencimento. */
export function lateDate(day: number) {
  const date = parseLocalDate(LATE_PAYMENT.due);
  date.setDate(date.getDate() + day);
  return date;
}

export const isWeekday = (date: Date) => date.getDay() !== 0 && date.getDay() !== 6;

/** A multa, cobrada uma vez. */
export const lateFee = () => cents(LATE_PAYMENT.amount * LATE_PAYMENT.fee);

/** A mora: simples, por dia corrido, sempre sobre a parcela. */
export const lateInterest = (days: number) =>
  cents((LATE_PAYMENT.amount * LATE_PAYMENT.interestPerMonth * Math.max(0, days)) / 30);

/**
 * O juro a mais no cheque especial ao fim de cada dia, de 0 a 90: Selic ao mês mais 7,02 pontos, cobrado a cada pregão sobre o
 * saldo negativo, que já traz o juro anterior. O exemplo ignora feriados.
 */
export const OVERDRAFT_EXTRA: readonly number[] = (() => {
  const daily = (1 + monthlyRate(LATE_PAYMENT.selic) + LATE_PAYMENT.overdraftSpread) ** (12 / 252) - 1;
  const extra = [0];
  let owed: number = LATE_PAYMENT.amount;
  for (let day = 1; day <= LATE_PAYMENT.days; day += 1) {
    if (isWeekday(lateDate(day))) owed = cents(owed + cents(owed * daily));
    extra.push(cents(owed - LATE_PAYMENT.amount));
  }
  return extra;
})();

/**
 * Linha do tempo do atraso. `due`: a parcela venceu; `fee`: a multa caiu; `day`: o dia do calendário (0 a 90), que anda em
 * `move` segundos; `bars` e `overdraftBars`: os meses já fechados em cada coluna; `dock`: o painel da nota; `penalized`: os
 * 10 pontos saíram; `repriced`: o próximo empréstimo; `year`: meses passados depois do 3º (0 a 9); `overdraft`: a comparação.
 */
export const LATE_TIMELINE = (() => {
  const at = (
    start: number,
    step: number,
    state: Partial<{
      due: boolean;
      fee: boolean;
      day: number;
      bars: number;
      overdraft: boolean;
      overdraftDay: number;
      overdraftBars: number;
      dock: boolean;
      penalized: boolean;
      repriced: boolean;
      year: number;
      badge: "late" | "fee" | "same" | "points" | "compound" | "times" | "none";
      move: number;
    }>,
  ) => ({
    start,
    step,
    due: true,
    fee: true,
    day: 0,
    bars: 0,
    overdraft: false,
    overdraftDay: 0,
    overdraftBars: 0,
    dock: false,
    penalized: false,
    repriced: false,
    year: 0,
    badge: "none" as const,
    move: 0,
    ...state,
  });
  const end = { day: LATE_PAYMENT.days, bars: 3 };
  const noted = { ...end, dock: true };
  const dropped = { ...noted, penalized: true };
  const compare = { ...end, overdraft: true };
  return timeline(
    at(0, 0, { due: false, fee: false }),
    at(1.2, 0, { fee: false, badge: "late" }),
    at(2.6, 0, { badge: "fee" }),
    at(5, 1, {}),
    at(5.6, 1, { day: 30, move: 1.6 }),
    at(7.2, 1, { day: 30, bars: 1 }),
    at(7.6, 1, { day: 60, bars: 1, move: 1.6 }),
    at(9.2, 1, { day: 60, bars: 2, badge: "same" }),
    at(9.6, 1, { day: 90, bars: 2, badge: "same", move: 1.6 }),
    at(11.2, 1, { ...end, badge: "same" }),
    at(12.5, 2, noted),
    at(13.8, 2, { ...dropped, badge: "points" }),
    at(15.3, 2, { ...dropped, badge: "points", repriced: true }),
    at(15.4, 2, { ...dropped, badge: "points", repriced: true, year: 9, move: 1.5 }),
    at(18.5, 3, { ...end }),
    at(19.9, 3, compare),
    at(20.5, 3, { ...compare, overdraftDay: 30, move: 1.6 }),
    at(22.1, 3, { ...compare, overdraftDay: 30, overdraftBars: 1, badge: "compound" }),
    at(22.5, 3, { ...compare, overdraftDay: 60, overdraftBars: 1, badge: "compound", move: 1.6 }),
    at(24.1, 3, { ...compare, overdraftDay: 60, overdraftBars: 2, badge: "compound" }),
    at(24.5, 3, { ...compare, overdraftDay: 90, overdraftBars: 2, badge: "compound", move: 1.6 }),
    at(26.1, 3, { ...compare, overdraftDay: 90, overdraftBars: 3, badge: "compound" }),
    at(26.4, 3, { ...compare, overdraftDay: 90, overdraftBars: 3, badge: "times" }),
  );
})();

// Fundos e gestoras

/** As 100 cotas do exemplo de ágio: o que a gestora tem por elas, o último negócio e a média que conta no ranking. */
export const FUND_PREMIUM = {
  cash: 1_500,
  fixedIncome: 3_500,
  stocks: 5_000,
  dealPerQuota: 110,
  rankingPerQuota: 106,
  quotas: 100,
  rankingBand: 0.3,
} as const;

export function fundPremiumExample() {
  const { cash, fixedIncome, stocks, dealPerQuota, rankingPerQuota, quotas, rankingBand } = FUND_PREMIUM;
  const fair = cash + fixedIncome + stocks;
  const price = dealPerQuota * quotas;
  return {
    fair,
    price,
    premium: price - fair,
    priceToBook: price / fair,
    ranking: rankingPerQuota * quotas,
    floor: fair * (1 - rankingBand),
    ceiling: fair * (1 + rankingBand),
  };
}

/** Linha do tempo do ágio. `parts`: quantas partes da carteira da gestora estão na coluna; `price`: o que se paga pelas cotas. */
export const FUND_PREMIUM_TIMELINE = (() => {
  const { fair, price } = fundPremiumExample();
  const at = (
    start: number,
    step: number,
    state: Partial<{ parts: number; price: number; premium: boolean; lost: boolean; ranking: boolean }>,
  ) => ({ start, step, parts: 3, price: 0, premium: false, lost: false, ranking: false, ...state });
  const fallen = { price: fair, premium: true, lost: true };
  return timeline(
    at(0, 0, { parts: 0 }),
    at(0.3, 0, { parts: 1 }),
    at(1.1, 0, { parts: 2 }),
    at(1.9, 0, {}),
    at(5, 1, {}),
    at(5.7, 1, { price }),
    at(9.5, 2, { price, premium: true }),
    at(15, 3, { price, premium: true }),
    at(15.8, 3, fallen),
    at(20.5, 4, fallen),
    at(21.1, 4, { ...fallen, ranking: true }),
  );
})();

/** As 100 cotas do exemplo das taxas, mês a mês, em três semestres, e o caixa do passo da taxa a pagar. */
export const FUND_FEES = {
  initial: 10_000,
  managementRate: 0.015,
  performanceRate: 0.2,
  cdiPerSemester: 0.04,
  /** O valor das cotas no fim de cada mês; o primeiro é o ponto de partida, já sem a taxa do semestre anterior. */
  firstSemester: [10_000, 10_000, 10_220, 10_430, 10_640, 10_830, 11_000],
  secondSemester: [10_880, 10_740, 10_600, 10_500, 10_590, 10_700, 10_800],
  thirdSemester: [10_800, 11_010, 11_260, 11_500, 11_770, 12_020, 12_268],
  cash: 40,
  income: 90,
} as const;

export function fundFeesExample() {
  const { initial, managementRate, performanceRate, cdiPerSemester, cash, income } = FUND_FEES;
  const { firstSemester, secondSemester, thirdSemester } = FUND_FEES;
  const growth = 1 + cdiPerSemester;
  const fee = (value: number, line: number) => performanceRate * Math.max(0, value - line);

  const firstLine = initial * growth;
  const firstFee = fee(firstSemester[6], firstLine);
  const firstMark = firstSemester[6] - firstFee;
  // Sem cobrança no fim do ano, a marca e a data dela continuam: a linha segue subindo do mesmo ponto
  const secondLine = firstMark * growth;
  const thirdLine = firstMark * growth ** 2;
  const thirdFee = fee(thirdSemester[6], thirdLine);

  const monthEnds = [firstSemester, secondSemester, thirdSemester].flatMap((semester) => semester.slice(1));
  /** A administração somada até o fim do mês `month`. */
  const management = (month: number) =>
    monthEnds.slice(0, month).reduce((total, value) => total + (value * managementRate) / 12, 0);

  const due = Math.round(thirdFee);
  const paidNow = Math.min(cash, due);
  const owed = due - paidNow;

  return {
    firstLine,
    firstFee,
    firstMark,
    secondLine,
    secondFee: fee(secondSemester[6], secondLine),
    thirdLine,
    thirdFee,
    secondMark: thirdSemester[6] - thirdFee,
    monthlyManagement: (initial * managementRate) / 12,
    management,
    due,
    paidNow,
    owed,
    left: income - owed,
  };
}

/**
 * Linha do tempo das taxas. `month`: o mês do relógio (0 a 18); `line`: a linha do CDI desenhada; `slice`: a fatia do gestor em
 * destaque (semestre 1 ou 3); `firstCut` e `secondCut`: a performance já saiu; `results`: semestres fechados; `cash`: o estágio
 * do caixa no passo da taxa a pagar (0 antes dele, 1 a dívida, 2 o caixa paga, 3 entra dinheiro, 4 a dívida quitada).
 */
export const FUND_FEES_TIMELINE = (() => {
  const at = (
    start: number,
    step: number,
    state: Partial<{
      month: number;
      line: boolean;
      slice: 0 | 1 | 3;
      firstCut: boolean;
      secondCut: boolean;
      results: number;
      cash: number;
      move: number;
    }>,
  ) => ({
    start,
    step,
    month: 0,
    line: false,
    slice: 0 as const,
    firstCut: false,
    secondCut: false,
    results: 0,
    cash: 0,
    move: 0,
    ...state,
  });
  const first = { month: 6, line: true };
  const paid = { ...first, firstCut: true, results: 1 };
  const second = { ...paid, month: 12 };
  const third = { ...second, month: 18, results: 2 };
  const end = { ...third, secondCut: true, results: 3 };
  return timeline(
    at(0, 0, {}),
    at(0.3, 0, { month: 6, move: 4.1 }),
    at(5, 1, { month: 6 }),
    at(5.3, 1, first),
    at(7, 1, { ...first, slice: 1 }),
    at(8.2, 1, paid),
    at(10, 2, paid),
    at(10.3, 2, { ...second, move: 4 }),
    at(14.5, 2, { ...second, results: 2 }),
    at(15.5, 3, { ...second, results: 2 }),
    at(15.8, 3, { ...third, move: 3.8 }),
    at(20.2, 3, { ...third, slice: 3 }),
    at(21.4, 3, end),
    at(23, 4, { ...end, cash: 1 }),
    at(24, 4, { ...end, cash: 2 }),
    at(25.4, 4, { ...end, cash: 3 }),
    at(26.4, 4, { ...end, cash: 4 }),
  );
})();

/** O ano das 100 cotas do exemplo de rendimento: o extrato de janeiro e o que a gestora pagou em cada mês. */
export const FUND_INCOME = {
  initial: 10_000,
  statement: [
    { label: "Dividendos das ações", value: 60 },
    { label: "Juros da renda fixa", value: 32.5 },
    { label: "Ganho nas vendas", value: 20 },
    { label: "Taxas da gestora", value: -12.5 },
  ],
  payoutRate: 0.95,
  paid: [95, 40, 55, 60, 0, 45, 50, 65, 30, 70, 35, 55],
  yearEnd: 10_800,
} as const;

export function fundIncomeExample() {
  const { initial, statement, payoutRate, paid, yearEnd } = FUND_INCOME;
  const profit = statement.reduce((total, line) => total + line.value, 0);
  const payout = profit * payoutRate;
  const received = paid.reduce<number>((total, value) => total + value, 0);
  const priceGain = yearEnd - initial;
  return {
    profit,
    payout,
    kept: profit - payout,
    beforePayment: initial + profit,
    afterPayment: initial + profit - payout,
    received,
    priceGain,
    totalGain: priceGain + received,
    priceReturn: priceGain / initial,
    totalReturn: (priceGain + received) / initial,
  };
}

/**
 * Linha do tempo do rendimento. `rows`: linhas do extrato na tela (a quinta é o lucro); `split`: 1 a sua parte, 2 o que fica na
 * cota; `paid`: o dinheiro caiu na conta; `months`: meses pagos no gráfico do ano (0 antes dele); `totals`: 1 só a cota, 2 a
 * soma com o rendimento, 3 a conclusão.
 */
export const FUND_INCOME_TIMELINE = (() => {
  const at = (
    start: number,
    step: number,
    state: Partial<{ rows: number; split: number; paid: boolean; months: number; totals: number }>,
  ) => ({ start, step, rows: 5, split: 0, paid: false, months: 0, totals: 0, ...state });
  const split = { split: 2 };
  const year = { split: 2, paid: true };
  const full = { ...year, months: FUND_INCOME.paid.length };
  return timeline(
    at(0, 0, { rows: 0 }),
    at(0.3, 0, { rows: 1 }),
    at(1.15, 0, { rows: 2 }),
    at(2, 0, { rows: 3 }),
    at(2.85, 0, { rows: 4 }),
    at(3.9, 0, {}),
    at(5.5, 1, {}),
    at(5.9, 1, { split: 1 }),
    at(6.8, 1, split),
    at(9, 2, split),
    at(10.1, 2, { ...split, paid: true }),
    at(13.5, 3, { ...year, months: 1 }),
    ...FUND_INCOME.paid.slice(1).map((_, index) => at(14.5 + index * 0.4, 3, { ...year, months: index + 2 })),
    at(20, 4, full),
    at(20.6, 4, { ...full, totals: 1 }),
    at(21.5, 4, { ...full, totals: 2 }),
    at(22.8, 4, { ...full, totals: 3 }),
  );
})();

/** A gestora do exemplo de controle e a fusão em que ela some numa de cota mais cara. */
export const FUND_CONTROL = {
  quotas: 10_000,
  yours: 5_800,
  issued: 2_000,
  merger: { quotas: 100, price: 50, survivorPrice: 100 },
  /** A parte que votou a favor em cada gestora. */
  votes: { absorbed: 0.64, survivor: 0.71 },
} as const;

/** As cotas que garantem o controle: a primeira acima da metade. */
export const controlQuotas = (total: number) => Math.floor(total / 2) + 1;

export function fundControlExample() {
  const { quotas, yours, issued, merger } = FUND_CONTROL;
  const value = merger.quotas * merger.price;
  return {
    control: controlQuotas(quotas),
    slack: yours - controlQuotas(quotas),
    diluted: yours / (quotas + issued),
    missing: controlQuotas(quotas + issued) - yours,
    swapped: value / merger.survivorPrice,
    value,
  };
}

/**
 * Linha do tempo do controle. `yours` e `total`: as suas cotas e as da gestora; `view`: o plenário, a troca de cotas ou a
 * votação; `swapped`: as cotas já trocadas; `voted`: os placares; `fork`: o destino de cada voto; `covered`: o caixa das saídas.
 */
export const FUND_CONTROL_TIMELINE = (() => {
  const { quotas, yours, issued } = FUND_CONTROL;
  const { control } = fundControlExample();
  const at = (
    start: number,
    step: number,
    state: Partial<{
      yours: number;
      total: number;
      view: "seats" | "swap" | "vote";
      swapped: boolean;
      voted: boolean;
      fork: boolean;
      covered: boolean;
    }>,
  ) => ({
    start,
    step,
    yours,
    total: quotas as number,
    view: "seats" as const,
    swapped: false,
    voted: false,
    fork: false,
    covered: false,
    ...state,
  });
  const vote = { view: "vote" as const, swapped: true };
  return timeline(
    at(0, 0, { yours: 0 }),
    at(0.3, 0, {}),
    at(4.5, 1, {}),
    at(5.5, 1, { yours: control }),
    at(7.6, 1, { yours: control - 1 }),
    at(9.5, 2, {}),
    at(10.4, 2, { total: quotas + issued }),
    at(14.5, 3, { view: "swap" }),
    at(16.2, 3, { view: "swap", swapped: true }),
    at(20, 4, vote),
    at(20.8, 4, { ...vote, voted: true }),
    at(22.2, 4, { ...vote, voted: true, fork: true }),
    at(23.6, 4, { ...vote, voted: true, fork: true, covered: true }),
  );
})();

/** A emissão do exemplo: as cotas novas, quem compra cada parte e a sua posição antes dela. */
export const FUND_ISSUANCE = {
  quotas: 500,
  price: 100,
  marketPrice: 110,
  existing: 5_000,
  yours: 500,
  othersBuy: 250,
  botsBuy: 30,
  /** O ágio a partir do qual o Mercado leva a sobra inteira. */
  fullPremium: 0.2,
  commissionRate: 0.01,
  preferenceSessions: 10,
  leftoverSessions: 5,
} as const;

export function fundIssuanceExample() {
  const { quotas, price, marketPrice, existing, yours, othersBuy, botsBuy, fullPremium, commissionRate } =
    FUND_ISSUANCE;
  const right = (quotas * yours) / existing;
  const leftover = quotas - right - othersBuy;
  const premium = marketPrice / price - 1;
  const market = Math.round(((leftover - botsBuy) * premium) / fullPremium);
  const born = right + othersBuy + botsBuy + market;
  const commission = (right + othersBuy + botsBuy) * price * commissionRate;
  return {
    right,
    premium,
    market,
    born,
    unsold: quotas - born,
    paid: born * price,
    commission,
    cashIn: born * price - commission,
    shareBefore: yours / existing,
    shareBuying: (yours + right) / (existing + born),
    shareSkipping: yours / (existing + born),
  };
}

/**
 * Linha do tempo da emissão. `facts`: dados da oferta na tela; `day`: o pregão do relógio, a partir de 0 (-1 antes de abrir);
 * `buyers`: compradores que já levaram (você, outros cotistas, bots, Mercado); `gone`: o que sobrou não nasce; `fee`: a
 * comissão saiu; `bars`: barras da sua parte na gestora.
 */
export const FUND_ISSUANCE_TIMELINE = (() => {
  const at = (
    start: number,
    step: number,
    state: Partial<{
      facts: number;
      day: number;
      move: number;
      buyers: number;
      gone: boolean;
      fee: boolean;
      bars: number;
    }>,
  ) => ({ start, step, facts: 3, day: -1, move: 0, buyers: 0, gone: false, fee: false, bars: 0, ...state });
  const { preferenceSessions, leftoverSessions } = FUND_ISSUANCE;
  const last = preferenceSessions + leftoverSessions - 1;
  const preference = { day: preferenceSessions - 1 };
  const sold = { day: last, buyers: 4 };
  const closed = { ...sold, gone: true, fee: true };
  return timeline(
    at(0, 0, { facts: 0 }),
    at(0.5, 0, { facts: 1 }),
    at(1.3, 0, { facts: 2 }),
    at(2.1, 0, {}),
    at(5, 1, { day: 0 }),
    at(5.3, 1, { ...preference, move: 4 }),
    at(5.8, 1, { ...preference, move: 4, buyers: 1 }),
    at(7, 1, { ...preference, move: 4, buyers: 2 }),
    at(10.5, 2, { ...preference, buyers: 2 }),
    at(10.8, 2, { day: last, move: 1.7, buyers: 2 }),
    at(12.7, 2, { day: last, move: 1.7, buyers: 3 }),
    at(13.8, 2, sold),
    at(16, 3, sold),
    at(16.4, 3, { ...sold, gone: true }),
    at(17.9, 3, closed),
    at(21, 4, closed),
    at(21.4, 4, { ...closed, bars: 1 }),
    at(22.3, 4, { ...closed, bars: 2 }),
    at(23.3, 4, { ...closed, bars: 3 }),
  );
})();
