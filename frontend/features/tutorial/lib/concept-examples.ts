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
