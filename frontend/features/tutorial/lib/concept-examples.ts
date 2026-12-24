/** Contas dos exemplos fixos dos tópicos de conceito: a cena e os testes leem os mesmos números. */

import { displayMoneyWhole, displayNumericDayMonth, parseLocalDate } from "@/shared/lib/utils/display";
import { BACKTEST_ALL, BACKTEST_REPEATS, BACKTEST_RUN } from "./backtest-futures-runs";

// Alavancagem

/** Parte do valor da ordem que o jogador entrega de seu ao comprar com margem ou vender a descoberto (backend: OPENING_SHARE). */
export const OPENING_SHARE = 0.5;

/** Fração mínima da operação que precisa ser do jogador (backend: CALL_FLOOR). */
export const CALL_FLOOR = 0.3;

/** Quanto o preço anda contra, desde a abertura, até a chamada: a queda na margem e a alta no descoberto. */
export const CALL_MOVE = {
  margin: 1 - (1 - OPENING_SHARE) / (1 - CALL_FLOOR),
  short: (1 + OPENING_SHARE) / (1 + CALL_FLOOR) - 1,
} as const;

/** Pregões de um ano, como o motor divide o juro e o aluguel. */
export const BUSINESS_DAYS = 252;

/** R$ 10.000 do jogador em ações de R$ 20, com três tamanhos de dívida; a cena segue a do meio. */
export const LEVERAGE_EXAMPLE = { own: 10_000, size: 1_000, price: 20, debts: [5_000, 10_000, 20_000] } as const;

/** Os preços da cena: a ação sobe 10%, volta ao preço da compra e cai 10%. */
export const LEVERAGE_PATH = [
  20, 20.3, 20.1, 20.7, 21.2, 21, 21.6, 22, 21.5, 21.1, 20.6, 20.2, 20, 19.7, 19.9, 19.2, 18.6, 18.8, 18.3, 18,
] as const;

/** Os índices de `LEVERAGE_PATH` em que a alta, a volta e a queda chegam. */
export const LEVERAGE_MARKS = { up: 7, back: 12, down: 19 } as const;

/** A posição quando os ativos valem `value`: o que é do jogador desconta a dívida, e a alavancagem é uma sobre o outro. */
export function leverageState(value: number, debt: number) {
  const own = value - debt;
  return { value, debt, own, ratio: debt / own };
}

/** A queda do ativo que leva todo o dinheiro de quem pegou `debt` emprestado. */
export const zeroDrop = (debt: number) => LEVERAGE_EXAMPLE.own / (LEVERAGE_EXAMPLE.own + debt);

/** Quanto o dinheiro do jogador anda quando o ativo anda `move`. */
export const leveragedMove = (move: number, debt: number) => move * (1 + debt / LEVERAGE_EXAMPLE.own);

// Corte de perdas forçado

/** 100 ações a R$ 40, metade do jogador: a margem é vendida a `sale` e o descoberto recomprado a `rebuy`. */
export const CUT_EXAMPLE = { size: 100, price: 40, own: 2_000, debt: 2_000, sale: 27, rebuy: 47.2 } as const;

/** Os fechamentos até a chamada: caindo na margem, subindo no descoberto. */
export const CUT_CLOSES = [40, 39.2, 37.5, 36.1, 34, 32.4, 31, 29.6, 28] as const;
export const CUT_SHORT_CLOSES = [40, 41, 40.6, 42.5, 43.9, 45.1, 46.8] as const;

/** O dinheiro da venda a descoberto mais a garantia do jogador, presos enquanto a venda está aberta. */
export const CUT_LOCKED = CUT_EXAMPLE.price * CUT_EXAMPLE.size + CUT_EXAMPLE.own;

/** A compra com margem a um preço: do jogador é o valor menos a dívida. */
export function marginPosition(price: number) {
  const value = price * CUT_EXAMPLE.size;
  const own = value - CUT_EXAMPLE.debt;
  return { value, own, share: own / value };
}

/** A venda a descoberto a um preço: do jogador é o que sobra do preso depois de pagar a recompra. */
export function shortPosition(price: number) {
  const cost = price * CUT_EXAMPLE.size;
  const own = CUT_LOCKED - cost;
  return { cost, own, share: own / cost };
}

/** O preço em que a parte do jogador cai a 30%, na margem e no descoberto. */
export const marginCallPrice = () => CUT_EXAMPLE.debt / (1 - CALL_FLOOR) / CUT_EXAMPLE.size;
export const shortCallPrice = () => CUT_LOCKED / (1 + CALL_FLOOR) / CUT_EXAMPLE.size;

// Empréstimo, margem ou descoberto

/** R$ 10.000 do jogador movendo R$ 20.000 em ações; o empréstimo é pago em 12 parcelas. */
export const TRIO_EXAMPLE = { own: 10_000, moved: 20_000, months: 12 } as const;

/** Quanto o preço andou contra, em %, ponto a ponto da cena; negativo é a favor. */
export const TRIO_AGAINST = [0, 4, 8, 12, 17, 22, 26, 30, 34, 36, 30, 20, 10, 2, -5] as const;

/** O ponto de `TRIO_AGAINST` em que cada um recebe a chamada e o quanto contra está a abertura seguinte, que fecha. */
export const TRIO_EXITS = { short: { at: 4, against: 18 }, margin: { at: 7, against: 31 } } as const;

/** O que resta do dinheiro do jogador com o preço `against` % contra. */
export const trioMoney = (against: number) => TRIO_EXAMPLE.own - (TRIO_EXAMPLE.moved * against) / 100;

/** O que cada um cobra: a parcela por mês, e o juro sobre o emprestado e o aluguel sobre o vendido por pregão. */
export function trioCosts({ marginRate, rentalRate }: { marginRate: number; rentalRate: number }) {
  const { own, moved, months } = TRIO_EXAMPLE;
  return {
    installment: priceSchedule(own, LOAN_ANNUAL_RATE, months).installment,
    interest: ((moved - own) * marginRate) / BUSINESS_DAYS,
    rent: (moved * rentalRate) / BUSINESS_DAYS,
  };
}

// Ganho e perda na operação alavancada

/**
 * Os degraus de preço da compra com margem e da venda a descoberto: 10% a favor, 10% contra, a chamada, 50% e 100%
 * contra. `result` é o ganho em reais e `ofOwn` a fração do dinheiro do jogador que ele representa.
 */
export function leverageLadder({ side, price, size }: { side: "margin" | "short"; price: number; size: number }) {
  const against = side === "margin" ? -1 : 1;
  const stop = (move: number) => ({
    move,
    price: price * (1 + move),
    result: -against * move * price * size,
    ofOwn: (-against * move) / OPENING_SHARE,
  });
  return {
    own: price * size * OPENING_SHARE,
    stops: [
      stop(-against * 0.1),
      stop(against * 0.1),
      stop(against * CALL_MOVE[side]),
      stop(against * 0.5),
      stop(against),
    ] as const,
  };
}

// Médias móveis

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

/** Uma fila do livro: o lado, o preço e quantos lotes esperam nele. */
export interface BookQueue {
  side: "sell" | "buy";
  price: number;
  lots: number;
}

/** O livro da cena. `mine` é a ordem limitada do jogador, abaixo da melhor compra, então espera na fila. */
export const ORDER_BOOK_EXAMPLE = {
  lot: 100,
  /** Quantidade que o jogador quer comprar, nas duas ordens. */
  quantity: 400,
  limitPrice: 12.3,
  queues: {
    s1: { side: "sell", price: 12.35, lots: 2 },
    s2: { side: "sell", price: 12.37, lots: 3 },
    s3: { side: "sell", price: 12.4, lots: 5 },
    b1: { side: "buy", price: 12.33, lots: 4 },
    b2: { side: "buy", price: 12.31, lots: 3 },
    b3: { side: "buy", price: 12.3, lots: 1 },
    mine: { side: "buy", price: 12.3, lots: 4 },
    b4: { side: "buy", price: 12.28, lots: 6 },
    // O livro enquanto o preço sobe
    r1: { side: "sell", price: 12.52, lots: 2 },
    r2: { side: "sell", price: 12.55, lots: 4 },
    q1: { side: "buy", price: 12.5, lots: 3 },
    q2: { side: "buy", price: 12.46, lots: 2 },
    u1: { side: "sell", price: 12.82, lots: 3 },
    u2: { side: "sell", price: 12.85, lots: 5 },
    v1: { side: "buy", price: 12.8, lots: 4 },
    v2: { side: "buy", price: 12.76, lots: 3 },
    v3: { side: "buy", price: 12.71, lots: 2 },
  },
  /** As filas em cena em cada momento: as vendas da mais cara à melhor e as compras da melhor à mais barata. */
  stages: {
    open: { sells: ["s3", "s2", "s1"], buys: ["b1", "b2", "b3", "b4"] },
    queued: { sells: ["s3", "s2", "s1"], buys: ["b1", "b2", "b3", "mine", "b4"] },
    rising: { sells: ["r2", "r1"], buys: ["q1", "q2", "b3", "mine"] },
    risen: { sells: ["u2", "u1"], buys: ["v1", "v2", "v3", "b3", "mine"] },
  },
} as const satisfies {
  lot: number;
  quantity: number;
  limitPrice: number;
  queues: Record<string, BookQueue>;
  stages: Record<string, { sells: readonly string[]; buys: readonly string[] }>;
};

const cents = (value: number) => Math.round(value * 100) / 100;

/** A ordem a mercado percorre as vendas da mais barata para a mais cara até completar a quantidade. */
function marketFill(sells: readonly { price: number; size: number }[], quantity: number) {
  let missing = quantity;
  const fills: { price: number; size: number }[] = [];
  for (const offer of sells) {
    const size = Math.min(offer.size, missing);
    if (size <= 0) break;
    fills.push({ price: offer.price, size });
    missing -= size;
  }
  const total = cents(fills.reduce((sum, fill) => sum + fill.price * fill.size, 0));
  return { fills, total, average: total / (quantity - missing) };
}

/** A mesma compra a mercado e na limitada, a diferença entre as pontas do livro e o ganho se o preço sobe. */
export function orderTypesExample() {
  const { lot, quantity, limitPrice, queues } = ORDER_BOOK_EXAMPLE;
  const sells = [queues.s1, queues.s2, queues.s3].map(({ price, lots }) => ({ price, size: lots * lot }));
  const market = marketFill(sells, quantity);
  const limitTotal = cents(limitPrice * quantity);
  return {
    market,
    limitTotal,
    saving: cents(market.total - limitTotal),
    spread: cents(queues.s1.price - queues.b1.price),
    riseGain: cents((queues.v1.price - market.average) * quantity),
  };
}

/** A abertura no livro é o primeiro trecho; cada um para um quadro antes do seguinte. */
export const ORDER_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 9.45 }],
  [9.5, 1, { until: 22.45 }],
  [22.5, 2, { until: 35.45 }],
  [35.5, 3, { until: 47.45 }],
  [47.5, 4, { until: 60.45 }],
  [60.5, 5, { until: 71.5 }],
);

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

/**
 * Inflação e poder de compra: R$ 10.000 por 10 anos com a inflação a 6% ao ano, parados ou rendendo 5% ou 8% ao ano.
 * A compra que hoje custa R$ 10.000 se divide em `units` partes iguais.
 */
export const REAL = { start: 10_000, inflation: 0.06, years: 10, units: 100, idle: 0, low: 0.05, high: 0.08 } as const;

/** O dinheiro depois de `years` anos rendendo `rate` ao ano. */
export const moneyAfter = (rate: number, years: number) => REAL.start * (1 + rate) ** years;

/** Quanto custa, depois de `years` anos, a compra que hoje sai por `REAL.start`. */
export const priceAfter = (years: number) => moneyAfter(REAL.inflation, years);

/** Quantas partes da compra o dinheiro alcança depois de `years` anos. */
export const unitsAfter = (rate: number, years: number) =>
  Math.round((moneyAfter(rate, years) / priceAfter(years)) * REAL.units);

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
  /** O prazo mais curto de empréstimo que o jogo oferece, em meses. */
  loanTerm: 6,
} as const;

const CDI_DAILY = (1 + LIQUIDITY.cdi) ** (1 / (LIQUIDITY.businessDaysPerMonth * 12)) - 1;

/** O saldo de um CDB depois de `months` meses, rendendo `share` do CDI: o motor rende por dia útil. */
export function cdbValue(share: number, months: number) {
  return LIQUIDITY.start * (1 + CDI_DAILY * share) ** (LIQUIDITY.businessDaysPerMonth * months);
}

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

/** O juro do empréstimo da mesma conta, com nota A e o prazo mais curto, pela Tabela Price. */
export function shortLoanCost() {
  return priceSchedule(LIQUIDITY.need, LOAN_ANNUAL_RATE, LIQUIDITY.loanTerm).totalInterest;
}

/** A previsão da meta: R$ 930.000 de patrimônio numa meta de R$ 1.500.000, com R$ 120.000 de ganho nos últimos 12 meses. */
export const GOAL = { target: 1_500_000, worth: 930_000, gain12: 120_000, window: 12 } as const;

/** O ritmo é o ganho médio por mês da janela; os meses até a meta são o que falta dividido pelo ritmo. */
export const goalPace = (gain: number = GOAL.gain12) => gain / GOAL.window;
export const monthsToGoal = (pace: number) => (GOAL.target - GOAL.worth) / pace;

// Boleta e renda variável

const typicalPrice = ({ high, low, close }: { high: number; low: number; close: number }) => (high + low + close) / 3;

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

/**
 * Marcação a mercado: R$ 20.000 num Prefixado de 5 anos a 11,80%, olhado 2 anos depois da compra, quando o título
 * novo paga 13,52%, e de novo como se pagasse 10%.
 */
export const MARK_TO_MARKET = {
  start: 20_000,
  term: 5,
  elapsed: 2,
  rate: 0.118,
  marketRate: 0.1352,
  lowerRate: 0.1,
} as const;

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
 * Linha do tempo de A previsão da meta. `road`: até onde a barra da meta enche (fração); `close`: o gráfico de perto, no
 * último ano; `columns`: os 12 meses desse ano em colunas; `bracket`: a soma deles; `l1`, `l2` e `l3`: as previsões a
 * R$ 10.000, R$ 12.000 e R$ 8.000 por mês, desenhadas em `move` segundos.
 */
export const GOAL_TIMELINE = (() => {
  const at = (
    start: number,
    step: number,
    state: Partial<{
      road: number;
      close: boolean;
      columns: boolean;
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
    close: false,
    columns: false,
    bracket: false,
    l1: false,
    l2: false,
    l3: false,
    move: 0,
    ...state,
  });
  const road = Math.floor((GOAL.worth / GOAL.target) * 100) / 100;
  const lastYear = { road, close: true, columns: true };
  const ahead = { road, columns: true };
  return timeline(
    at(0, 0, {}),
    at(0.4, 0, { road, move: 2 }),
    at(4, 1, { road, close: true }),
    at(4.8, 1, lastYear),
    at(6.4, 1, { ...lastYear, bracket: true }),
    at(8.6, 2, ahead),
    at(9.6, 2, { ...ahead, l1: true, move: 2.6 }),
    at(12.8, 2, { ...ahead, l1: true, l2: true, move: 1.3 }),
    at(14.4, 2, { ...ahead, l1: true, l2: true, l3: true, move: 1.5 }),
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

/**
 * O valor pela curva e o preço de mercado do título no ano `year` (fracionário) do exemplo: o preço é o vencimento
 * descontado à taxa do título novo, `newRate`.
 */
export function markToMarketAt(year: number, newRate: number = MARK_TO_MARKET.marketRate) {
  const { start, term, rate } = MARK_TO_MARKET;
  const maturity = start * (1 + rate) ** term;
  return {
    curve: start * (1 + rate) ** year,
    market: maturity / (1 + newRate) ** (term - year),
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
 * Linha do tempo da marcação. `year` é o dia de hoje no gráfico, que anda até ele em `move` segundos, acelerando e
 * freando; `now`: a linha de hoje; `proj`: a projeção da curva até o vencimento; `maturity`: o ponto do vencimento;
 * `back` e `lowerBack`: até que ano o preço de mercado, à taxa de hoje e à taxa menor, já foi descontado de trás para
 * a frente (5 = ainda não); `comparison`: as caixas do passo 2 (0 a 2) e `consequence` o que cada uma acarreta (0 a
 * 2); `why`: o preço com desconto e a conta dele; `market` e `markdown`: as células e o colchete de preço e de
 * marcação; `cards`: as peças do passo 3 (0 a 2) e `rows` as linhas da cobertura (0 a 3); `lower`: a taxa do título
 * novo caiu; `gain`: o preço de mercado subiu com ela; `lesson`: o fecho do passo 4; `wait`: o aviso do Tesouro Selic
 * no passo 5.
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
      lowerBack: number;
      comparison: number;
      consequence: number;
      why: boolean;
      market: boolean;
      markdown: boolean;
      cards: number;
      rows: number;
      lower: boolean;
      gain: boolean;
      lesson: boolean;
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
    lowerBack: 5,
    comparison: 0,
    consequence: 0,
    why: false,
    market: false,
    markdown: false,
    cards: 0,
    rows: 0,
    lower: false,
    gain: false,
    lesson: false,
    wait: false,
    ...state,
  });
  const { elapsed, term } = MARK_TO_MARKET;
  const reached = { year: elapsed, now: true, proj: true, maturity: true };
  const compared = { ...reached, comparison: 2, consequence: 2 };
  const priced = { ...compared, back: elapsed, why: true, market: true };
  const marked = { ...priced, markdown: true };
  const fallen = { ...marked, lower: true };
  const risen = { ...fallen, lowerBack: elapsed, gain: true, lesson: true };
  return timeline(
    at(0, 0, {}),
    at(0.6, 0, { year: elapsed, move: 2 }),
    at(2.6, 0, { year: elapsed, now: true }),
    at(2.8, 0, { year: elapsed, now: true, proj: true, move: 1.4 }),
    at(4.2, 0, reached),
    at(5.5, 1, reached),
    at(5.9, 1, { ...reached, comparison: 1 }),
    at(6.5, 1, { ...reached, comparison: 2 }),
    at(7.4, 1, { ...reached, comparison: 2, consequence: 1 }),
    at(8.6, 1, compared),
    at(9.6, 1, { ...compared, back: elapsed, move: 2 }),
    at(11.6, 1, priced),
    at(15.5, 2, priced),
    at(15.8, 2, marked),
    at(16.7, 2, { ...marked, cards: 1 }),
    at(17.9, 2, { ...marked, cards: 2 }),
    at(18.5, 2, { ...marked, cards: 2, rows: 1 }),
    at(19.1, 2, { ...marked, cards: 2, rows: 2 }),
    at(19.9, 2, { ...marked, cards: 2, rows: 3 }),
    at(22, 3, marked),
    at(22.6, 3, { ...fallen, move: 1.4 }),
    at(24.4, 3, { ...fallen, lowerBack: elapsed, move: 2 }),
    at(26.4, 3, { ...fallen, lowerBack: elapsed, gain: true }),
    at(28, 3, risen),
    at(31, 4, risen),
    at(31.5, 4, { ...risen, year: term, move: 4 }),
    at(36.1, 4, { ...risen, year: term, wait: true }),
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

/** Inflação e poder de compra. Cada trecho para um quadro antes do seguinte, como nas outras cenas com fala. */
export const REAL_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 10.95 }],
  [11, 1, { until: 16.95 }],
  [17, 2, { until: 23.45 }],
  [23.5, 3, { until: 29.95 }],
  [30, 4, { until: 37 }],
);

/** Liquidez e prazo, com os trechos parando do mesmo jeito. */
export const LIQUIDITY_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 10.95 }],
  [11, 1, { until: 16.95 }],
  [17, 2, { until: 24.95 }],
  [25, 3, { until: 37 }],
);

/**
 * Médias móveis. Cada trecho para um quadro antes do seguinte: a fala e a câmera de um passo começam no
 * `start` dele.
 */
export const MOVING_AVERAGES_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 12.45 }],
  [12.5, 1, { until: 21.45 }],
  [21.5, 2, { until: 37.95 }],
  [38, 3, { until: 53.95 }],
  [54, 4, { until: 68 }],
);

/** O saldo de volume: a conta, a regra, o trecho com direção, o de lado, o dia de volume fora do normal e o fecho. */
export const OBV_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 19.55 }],
  [19.6, 1, { until: 27.95 }],
  [28, 2, { until: 47.35 }],
  [47.4, 3, { until: 55.55 }],
  [55.6, 4, { until: 74.35 }],
  [74.4, 5, { until: 84 }],
);

export const MACD_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 14.95 }],
  [15, 1, { until: 29.95 }],
  [30, 2, { until: 43.95 }],
  [44, 3, { until: 57.95 }],
  [58, 4, { until: 69 }],
);

export const RSI_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 14.95 }],
  [15, 1, { until: 25.95 }],
  [26, 2, { until: 36.95 }],
  [37, 3, { until: 48.95 }],
  [49, 4, { until: 61.95 }],
  [62, 5, { until: 73 }],
);

export const STOCHASTIC_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 13.95 }],
  [14, 1, { until: 25.95 }],
  [26, 2, { until: 35.95 }],
  [36, 3, { until: 50.95 }],
  [51, 4, { until: 62 }],
);

export const RSI_OR_STOCHASTIC_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 11.95 }],
  [12, 1, { until: 23.95 }],
  [24, 2, { until: 37.95 }],
  [38, 3, { until: 50 }],
);

export const BOLLINGER_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 15.95 }],
  [16, 1, { until: 26.95 }],
  [27, 2, { until: 36.95 }],
  [37, 3, { until: 52.95 }],
  [53, 4, { until: 63 }],
);

export const ATR_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 13.95 }],
  [14, 1, { until: 21.95 }],
  [22, 2, { until: 35.95 }],
  [36, 3, { until: 50.95 }],
  [51, 4, { until: 60 }],
);

export const SUMMARY_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 8.95 }],
  [9, 1, { until: 16.95 }],
  [17, 2, { until: 25.95 }],
  [26, 3, { until: 43.95 }],
  [44, 4, { until: 53 }],
);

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
  [19, 19.1, 17.2, 17.74],
  [17.7, 17.8, 17.1, 17.3],
  [17.3, 17.4, 16.6, 16.8],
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
  [0.567, 18],
  [0.8, 17.2],
  [1, 17.74],
] as const;

/** Um pregão: [abertura, máxima, mínima, fechamento]. */
type SessionCandle = readonly [open: number, high: number, low: number, close: number];

/** A venda a mercado do stop sai na melhor compra do pregão: o preço típico menos um centavo. */
export const stopMarketSale = ([, high, low, close]: SessionCandle) => cents(typicalPrice({ high, low, close }) - 0.01);

/**
 * `day`: pregões fechados em cena; `live`: quanto do pregão do disparo já passou; `ghost`: pregões sem o gatilho;
 * `why`: o momento da comparação com a venda limitada (1 a limitada entra, 2 ela vende, 3 o stop fica guardado).
 */
export const STOP_TIMELINE = storyline(
  {
    day: 1,
    live: 0,
    ghost: 0,
    why: 0,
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
  [4.5, 1, { loss: false, ticket: false, why: 1 }],
  [7, 1, { why: 2 }],
  [10.5, 1, { ticket: true, why: 3 }],
  [13.5, 2, { why: 0 }],
  [13.8, 2, { day: 5, move: 2.9 }],
  [16.7, 2, { low: true, day: 7, move: 1.4 }],
  [18.5, 3, { low: false }],
  [18.9, 3, { live: 1, move: 3 }],
  [20.6, 3, { touched: true }],
  [21.6, 3, { sold: true }],
  [24, 4, { touched: false }],
  [24.5, 4, { ghost: 5, move: 3 }],
  [28.6, 4, { saved: true }],
);

/** Stop a mercado ou limitada: o mesmo gatilho, e o preço mínimo que a limitada aceita. */
export const STOP_LIMIT_PRICE = 17.8;

/** Os pregões da comparação: os de antes e o do disparo em cada um dos três casos, com o que vem depois dele. */
export const STOP_CHOICE_SESSIONS = {
  before: [
    [20.2, 20.5, 19.8, 20.1],
    [20.1, 20.2, 19.3, 19.5],
    [19.5, 19.7, 18.8, 18.9],
    [18.9, 19.1, 18.4, 18.6],
  ],
  calm: [[18.6, 18.6, 17.55, 17.85]],
  falling: [
    [17.1, 17.3, 16.3, 16.5],
    [16.4, 16.5, 15.6, 15.7],
    [15.7, 15.9, 14.8, 14.9],
    [14.9, 15, 14, 14.1],
    [14.1, 14.3, 13.3, 13.5],
  ],
  recovering: [
    [17.1, 17.3, 16.3, 16.5],
    [16.6, 17.2, 16.5, 17.1],
    [17.1, 17.7, 17, 17.6],
    [17.7, 18.5, 17.6, 18.4],
    [18.4, 18.9, 18.2, 18.8],
  ],
} as const;

/** Quanto a venda por `price` ganha ou perde sobre a compra do exemplo. */
export const stopResult = (price: number) => cents((price - STOP_EXAMPLE.buy) * STOP_EXAMPLE.size);

/**
 * O que cada stop consegue nos pregões a partir do disparo. A mercado leva a melhor compra do primeiro. A limitada leva
 * a mesma compra se ela alcança o limite; senão espera no livro e sai pelo próprio preço quando um pregão alcança. Sem
 * venda (`limit` nulo), o resultado dela é o do último fechamento.
 */
export function stopChoice([trigger, ...later]: readonly [SessionCandle, ...SessionCandle[]]) {
  const market = stopMarketSale(trigger);
  const waited = later.some((session) => stopMarketSale(session) >= STOP_LIMIT_PRICE) ? STOP_LIMIT_PRICE : null;
  const limit = market >= STOP_LIMIT_PRICE ? market : waited;
  const last = (later.at(-1) ?? trigger)[3];
  return { market, limit, marketResult: stopResult(market), limitResult: stopResult(limit ?? last) };
}

export const STOP_CHOICE_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 9.45 }],
  [9.5, 1, { until: 18.95 }],
  [19, 2, { until: 29.95 }],
  [30, 3, { until: 39.95 }],
  [40, 4, { until: 49.95 }],
  [50, 5, { until: 58 }],
);

/** Alvo e proteção: as duas saídas em % sobre o preço médio e o preço de hoje. */
export const TARGET_EXAMPLE = { size: 100, average: 20, today: 20.6, target: 0.1, protection: 0.05 } as const;

/** Preço de uma saída em % sobre um preço de referência; negativo na proteção. */
export const exitPrice = (percent: number, base: number = TARGET_EXAMPLE.average) => base * (1 + percent);

export const TARGET_HISTORY = [20.1, 19.9, 20.3, 20, 20.5, 20.2, 20.4, 20.8, 20.6] as const;

/** Os quatro finais: o caminho de hoje até a venda (`to`) e o que a ação faz depois dela (`after`). */
export const TARGET_ENDINGS = [
  { key: "fallGoesOn", exit: "protection", to: [20.3, 19.9, 19.6, 19.3, 19], after: [18.5, 18.2, 17.7, 17.4, 17] },
  { key: "fallTurns", exit: "protection", to: [20.2, 19.8, 19.9, 19.4, 19], after: [19.5, 19.9, 20.3, 20.8, 21] },
  { key: "riseTurns", exit: "target", to: [20.9, 21.2, 21.1, 21.6, 22], after: [21.6, 21.4, 21, 20.8, 20.5] },
  { key: "riseGoesOn", exit: "target", to: [20.9, 21.1, 21.5, 21.7, 22], after: [22.7, 23.2, 23.9, 24.3, 25] },
] as const;

export type TargetEnding = (typeof TARGET_ENDINGS)[number];

/** O preço em que cada saída vende. */
export const PAIR_PRICES = {
  target: cents(exitPrice(TARGET_EXAMPLE.target)),
  protection: cents(exitPrice(-TARGET_EXAMPLE.protection)),
} as const;

/** O resultado da posição que sai por `price`. */
export const pairResult = (price: number) => cents((price - TARGET_EXAMPLE.average) * TARGET_EXAMPLE.size);

/** O final com o par, que vende na saída, e sem ele, que carrega a ação até o último preço. */
export function pairOutcome({ exit, after }: Pick<TargetEnding, "exit" | "after">) {
  const sale = PAIR_PRICES[exit];
  const last = after[4];
  return { sale, last, withPair: pairResult(sale), without: pairResult(last) };
}

/** O que o par fez pelo jogador num final, comparado com carregar a ação. */
export function pairVerdict({ withPair, without }: Pick<ReturnType<typeof pairOutcome>, "withPair" | "without">) {
  const difference = displayMoneyWhole(Math.abs(withPair - without));
  if (withPair > without) return withPair < 0 ? `evitou perder mais ${difference}` : `garantiu ${difference} a mais`;
  return withPair < 0 ? `deixou de ganhar ${displayMoneyWhole(without)}` : `deixou de ganhar mais ${difference}`;
}

export const TARGET_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 10.95 }],
  [11, 1, { until: 19.95 }],
  [20, 2, { until: 33.95 }],
  [34, 3, { until: 47.95 }],
  [48, 4, { until: 60 }],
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

export const LEVERAGE_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 10.45 }],
  [10.5, 1, { until: 21.45 }],
  [21.5, 2, { until: 32.45 }],
  [32.5, 3, { until: 37.95 }],
  [38, 4, { until: 58.55 }],
  [58.6, 5, { until: 66 }],
);

export const CUT_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 5.95 }],
  [6, 1, { until: 15.95 }],
  [16, 2, { until: 28.75 }],
  [28.8, 3, { until: 40.95 }],
  [41, 4, { until: 62.35 }],
  [62.4, 5, { until: 69 }],
);

export const TRIO_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 8.55 }],
  [8.6, 1, { until: 21.55 }],
  [21.6, 2, { until: 32.95 }],
  [33, 3, { until: 43.95 }],
  [44, 4, { until: 61.55 }],
  [61.6, 5, { until: 69 }],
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

/**
 * `draw`: quanto do pregão do martelo já passou; `shrink`: a vela grande indo para o gráfico. `miss` e `missNext` contam
 * as velas do martelo que erra, e `named` põe o nome em cada um dos dois gráficos lado a lado.
 */
export const PATTERN_TIMELINE = storyline(
  {
    draw: 0,
    shrink: 0,
    fall: 0,
    next: 0,
    miss: 0,
    missNext: 0,
    anatomy: false,
    green: false,
    measures: false,
    sellers: false,
    buyers: false,
    hammer: false,
    hit: false,
    missed: false,
    score: false,
    named: false,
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
  [16.6, 3, { miss: 8, move: 1.6 }],
  [19.4, 3, { missNext: 5, move: 3 }],
  [22.8, 3, { missed: true }],
  [24.4, 3, { score: true }],
  [28, 4],
  [30, 4, { named: true }],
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

/** O empréstimo do exemplo: R$ 50.000 com a Selic a 10% e nota A. */
export const LOAN_RATE = {
  principal: 50_000,
  selic: 0.1,
  spread: 0.05,
  term: 24,
  longTerm: 48,
} as const;

/** A taxa mensal equivalente à anual. */
const monthlyRate = (annual: number) => (1 + annual) ** (1 / 12) - 1;

/** O juro do empréstimo: a Selic mais o acréscimo da nota. */
export const LOAN_ANNUAL_RATE = LOAN_RATE.selic + LOAN_RATE.spread;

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

// Quitar antes do prazo

/** O empréstimo do exemplo depois de `paid` parcelas, com o dinheiro da quitação rendendo abaixo ou acima do juro dele. */
export const PREPAY = { paid: 12, low: 0.1, high: 0.18 } as const;

/**
 * Quitar contra seguir pagando: `left` soma as parcelas que faltam, `owed` é o saldo de hoje e `saved` o juro que
 * ainda não correu. `low` e `high` são o que o saldo rende aplicado enquanto as parcelas saem dele, e a diferença
 * para o juro poupado.
 */
export function prepayExample() {
  const { principal, term } = LOAN_RATE;
  const schedule = priceSchedule(principal, LOAN_ANNUAL_RATE, term);
  const installment = Math.round(schedule.installment);
  const left = installment * (term - PREPAY.paid);
  const owed = Math.round(schedule.balance[PREPAY.paid]!);
  const saved = left - owed;
  const invest = (annual: number) => {
    const rate = monthlyRate(annual);
    let money = schedule.balance[PREPAY.paid]!;
    let earned = 0;
    for (let month: number = PREPAY.paid; month < term; month += 1) {
      earned += money * rate;
      money = money * (1 + rate) - schedule.installment;
    }
    const yielded = Math.round(earned);
    return { yielded, gap: Math.abs(yielded - saved) };
  };
  return { schedule, installment, left, owed, saved, low: invest(PREPAY.low), high: invest(PREPAY.high) };
}

/** As falas de cada passo de quitar antes, com os trechos parando um quadro antes do seguinte. */
export const PREPAY_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 8.95 }],
  [9, 1, { until: 20.95 }],
  [21, 2, { until: 27.95 }],
  [28, 3, { until: 34.95 }],
  [35, 4, { until: 48.55 }],
  [48.6, 5, { until: 59 }],
);

// IR e IOF da renda fixa

/** Os resgates da cena, em dias corridos: o do 10º dia, um em cada faixa do IR e o de um ano. */
export const TAX_DAYS = { early: 10, late: [90, 270, 540, 800], year: 366 } as const;

/** Os trechos da cena do imposto, parando do mesmo jeito. */
export const TAX_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 9.55 }],
  [9.6, 1, { until: 15.95 }],
  [16, 2, { until: 29.55 }],
  [29.6, 3, { until: 42.95 }],
  [43, 4, { until: 60.95 }],
  [61, 5, { until: 76 }],
);

/**
 * Linha do tempo do juro do empréstimo. `interest`: o juro do 1º mês em cena; `cursor`: até qual parcela o calendário
 * andou; `long`: quantas parcelas de 48 vezes apareceram. Cada valor chega lá em `move` segundos.
 */
export const LOAN_RATE_TIMELINE = (() => {
  const at = (
    start: number,
    step: number,
    state: Partial<{
      outline: boolean;
      rate: boolean;
      interest: boolean;
      cursor: number;
      compare: boolean;
      long: number;
      badge: "shrinking" | "double" | "none";
      move: number;
    }>,
  ) => ({
    start,
    step,
    outline: true,
    rate: true,
    interest: true,
    cursor: 0,
    compare: false,
    long: 0,
    badge: "none" as const,
    move: 0,
    ...state,
  });
  const { term, longTerm } = LOAN_RATE;
  const done = { cursor: term };
  return timeline(
    at(0, 0, { outline: false, rate: false, interest: false }),
    at(0.3, 0, { rate: false, interest: false }),
    at(0.7, 0, { interest: false, move: 0.9 }),
    at(2.5, 0, { move: 0.8 }),
    at(5, 1, { move: 0.5 }),
    at(5.5, 1, { cursor: 1, move: 0.6 }),
    at(6.4, 1, { cursor: 2, move: 1.5 }),
    at(7.9, 1, { cursor: term, move: 4.2 }),
    at(9.9, 1, { ...done, badge: "shrinking", move: 2.2 }),
    at(14, 2, { ...done, compare: true }),
    at(15.4, 2, { ...done, compare: true, long: longTerm, move: 4 }),
    at(19.7, 2, { ...done, compare: true, long: longTerm, badge: "double" }),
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
  quotas: 800,
  price: 100,
  marketPrice: 110,
  existing: 5_000,
  yours: 500,
  othersBuy: 400,
  botsBuy: 48,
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

// Trilha Governo e economia: exemplos e linhas do tempo das cenas

export const clampUnit = (value: number) => Math.min(1, Math.max(0, value));

/** Interpolação por trechos: entre pontos vizinhos é linear; fora deles, segura a ponta. */
function piecewise(xs: readonly number[], ys: readonly number[], x: number) {
  const next = xs.findIndex((point) => point >= x);
  if (next === 0) return ys[0]!;
  if (next < 0) return ys.at(-1)!;
  const [x0, x1, y0, y1] = [xs[next - 1]!, xs[next]!, ys[next - 1]!, ys[next]!];
  return y0 + ((y1 - y0) * (x - x0)) / (x1 - x0);
}

/** Selic e Copom: o corte de 13% para 12% contra 13% esperados, com a inflação acima do teto da meta. */
export const SELIC_COPOM = {
  amount: 10_000,
  selic: 13,
  cut: 12,
  /** Quanto a bolsa sobe por ponto de corte abaixo do esperado. */
  stocksPerPoint: 0.029,
  /** Datas das reuniões de um ano. */
  meetings: ["15/fev", "31/mar", "17/mai", "29/jun", "13/ago", "27/set", "11/nov", "27/dez"],
  credibilityLoss: 4,
  /** Pontos de IPCA por ponto de juro real abaixo da história, antes do peso da credibilidade. */
  inflationPerPoint: 0.3,
} as const;

export function selicExample() {
  const { amount, selic, cut, stocksPerPoint, meetings, credibilityLoss, inflationPerPoint } = SELIC_COPOM;
  const credibility = meetings.map((_, index) => 100 - credibilityLoss * (index + 1));
  const weight = 1 + (100 - credibility.at(-1)!) / 100;
  return {
    fixedBefore: (amount * selic) / 100,
    fixedAfter: (amount * cut) / 100,
    stocks: Math.round(amount * (Math.exp(stocksPerPoint * (selic - cut)) - 1)),
    credibility,
    purchases: Math.round((amount * inflationPerPoint * (selic - cut) * weight) / 100),
  };
}

/** A Selic em cena, que a linha do tempo move. */
const SELIC_START: number = SELIC_COPOM.selic;

/**
 * `fixed`, `stocks` e `shop`: os três efeitos crescendo (0 a 1). `pulse*`: o corte percorrendo o fio de cada efeito.
 * `sweep`: a passada pelas 8 reuniões do passo 2. `held`: quantas reuniões o ano já teve em 12%.
 */
export const SELIC_TIMELINE = storyline(
  {
    rate: SELIC_START,
    fixed: 0,
    expected: false,
    reach: false,
    sweep: -1,
    pulseFixed: 0,
    pulseStocks: 0,
    pulseShop: 0,
    stocks: 0,
    shop: 0,
    held: 0,
    seal: 0,
  },
  [0, 0],
  [0.3, 0, { fixed: 1, move: 1 }],
  [1.2, 0, { expected: true }],
  [6, 1],
  [6.4, 1, { reach: true, seal: 1 }],
  [7, 1, { sweep: 8, move: 3.8 }],
  [12.5, 2, { seal: 0 }],
  [12.9, 2, { reach: false, rate: SELIC_COPOM.cut, move: 1 }],
  [13, 2, { pulseFixed: 1, move: 0.8 }],
  [13.5, 2, { pulseStocks: 1, move: 0.8 }],
  [14.1, 2, { seal: 2 }],
  [14.2, 2, { stocks: 1, move: 0.9 }],
  [19, 3, { seal: 0 }],
  [19.8, 3, { held: 8, pulseShop: 1, move: 4 }],
  [19.9, 3, { seal: 3 }],
  [23.9, 3, { shop: 1, move: 1.6 }],
);

/** Juro real: a Selic e o IPCA de partida e os dois rumos que a Selic toma. */
export const REAL_RATE = {
  selic: 10,
  low: 7,
  high: 13,
  ipca: 4,
  /** Pontos de IPCA que a Selic 3 pontos fora do lugar soma ou tira em um ano. */
  push: 0.9,
  /** Crescimento do PIB em um ano com a Selic parada, em %. */
  growth: 2,
  /** Pontos de crescimento ao ano por ponto de juro real. */
  growthPerPoint: 0.4,
} as const;

/** Parte do efeito do juro que já chegou aos preços depois de `month` meses. */
const realRateReach = (month: number) => piecewise([0, 3, 6, 9, 12], [0, 0.15, 0.5, 0.85, 1], month);

/** O IPCA `month` meses depois da Selic mudar: `direction` é 1 com ela em alta, −1 em queda e 0 parada. */
export const realRateIpca = (month: number, direction: number) =>
  REAL_RATE.ipca - direction * REAL_RATE.push * realRateReach(month);

/** O tamanho do PIB com 100 hoje (`month` 0): antes, o caminho é o de sempre; depois, segue o rumo da Selic. */
export function realRateGdp(month: number, direction: number) {
  const { growth, growthPerPoint, high, selic } = REAL_RATE;
  const pace = month < 0 ? growth : growth - direction * growthPerPoint * (high - selic);
  return 100 + (pace * Math.min(month, 12)) / 12;
}

/** Os três fins de um ano: a Selic parada, em alta e em queda, com o juro real e o crescimento ganho ou perdido. */
export function realRateExample() {
  const scenario = (selic: number, direction: number) => {
    const ipca = realRateIpca(12, direction);
    return { selic, ipca, real: selic - ipca, growth: realRateGdp(12, direction) - realRateGdp(12, 0) };
  };
  return {
    today: scenario(REAL_RATE.selic, 0),
    high: scenario(REAL_RATE.high, 1),
    low: scenario(REAL_RATE.low, -1),
  };
}

/** Os trechos da cena do juro real, parando um quadro antes do seguinte. */
export const REAL_RATE_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 9.55 }],
  [9.6, 1, { until: 23.95 }],
  [24, 2, { until: 35.95 }],
  [36, 3, { until: 53.95 }],
  [54, 4, { until: 62 }],
);

/** Dívida, em % do PIB, a partir da qual o mercado cobra prêmio de risco. */
const RISK_PREMIUM_FLOOR = 50;

/** Prêmio de risco em pontos para uma dívida em % do PIB. */
export const riskPremium = (ratio: number) => 2 * (Math.exp(0.02 * Math.max(0, ratio - RISK_PREMIUM_FLOOR)) - 1);

/** Ligações da economia: um corte de imposto de 2% do PIB que vale para sempre, com a dívida em 80% do PIB. */
export const ECONOMY_LINKS = {
  /** Corte de imposto, em % do PIB. */
  cut: 2,
  /** 1% do PIB, em R$ bilhões. */
  gdpPercent: 74,
  /** Dívida de partida, em % do PIB. */
  debt: 80,
  impulse: 0.5,
  crowdingOut: 0.75,
  okun: 0.5,
  phillips: 0.35,
  stocksPerGdp: 2.5,
  stocksPerPremium: 2.9,
  months: 48,
} as const;

interface EconomyState {
  /** Crescimento a mais, em pontos ao ano. */
  growth: number;
  /** PIB acima da história, em %. */
  gdp: number;
  /** Desemprego contra a história, em pontos. */
  unemployment: number;
  /** IPCA a mais, em pontos. */
  inflation: number;
  /** Dívida a mais, em pontos do PIB. */
  debt: number;
  /** Prêmio de risco a mais, em pontos. */
  premium: number;
}

const ECONOMY_PATH: readonly EconomyState[] = (() => {
  const { cut, debt, impulse, crowdingOut, okun, phillips, months } = ECONOMY_LINKS;
  const unemploymentKept = 0.5 ** (1 / 36);
  let growth = 0;
  let gdp = 0;
  let unemployment = 0;
  let extra = 0;
  const path: EconomyState[] = [{ growth: 0, gdp: 0, unemployment: 0, inflation: 0, debt: 0, premium: 0 }];
  for (let month = 1; month <= months; month++) {
    // O empurrão vem da piora do resultado em 12 meses; depois o imposto menor é o novo normal
    const push = month <= 12 ? impulse * cut : 0;
    const premium = riskPremium(debt + extra * 100) - riskPremium(debt);
    // O crescimento anda um quarto do caminho até o alvo a cada mês, e o PIB acumula o que ele rende
    growth += 0.25 * (push - crowdingOut * Math.max(0, premium) - growth);
    gdp += growth / 12;
    unemployment = unemployment * unemploymentKept - (okun * growth) / 12;
    // O corte vira dívida, que paga juros
    extra += cut / 100 / 12 + (extra * 0.05) / 12;
    path.push({ growth, gdp, unemployment, inflation: -phillips * unemployment, debt: extra * 100, premium });
  }
  return path;
})();

/** O painel da economia no mês pedido (0 a 48), interpolado entre os meses inteiros. */
export function economyAt(month: number): EconomyState {
  const clamped = Math.min(ECONOMY_LINKS.months, Math.max(0, month));
  const before = ECONOMY_PATH[Math.floor(clamped)]!;
  const after = ECONOMY_PATH[Math.ceil(clamped)]!;
  const part = clamped - Math.floor(clamped);
  const mix = (key: keyof EconomyState) => before[key] + (after[key] - before[key]) * part;
  return {
    growth: mix("growth"),
    gdp: mix("gdp"),
    unemployment: mix("unemployment"),
    inflation: mix("inflation"),
    debt: mix("debt"),
    premium: mix("premium"),
  };
}

/** Quanto R$ 10 mil em ações ganham ou perdem com o PIB e o prêmio de risco do painel. */
export function economyStocks({ gdp, premium }: Pick<EconomyState, "gdp" | "premium">) {
  const { stocksPerGdp, stocksPerPremium } = ECONOMY_LINKS;
  return 10_000 * (Math.exp((stocksPerGdp * gdp - stocksPerPremium * premium) / 100) - 1);
}

/** Crescimento a mais do ano `year` (0 é o primeiro), somado mês a mês até o mês do relógio. */
export function economyYearGrowth(year: number, month: number) {
  const months = ECONOMY_PATH.slice(12 * year + 1, Math.min(12 * year + 12, Math.floor(month)) + 1);
  return months.reduce((total, state) => total + state.growth, 0) / 12;
}

/** `drawn`: quantas setas do mapa já foram percorridas, na ordem em que acendem. */
export const ECONOMY_TIMELINE = storyline(
  { month: 0, drawn: 0, ended: false },
  [0, 0],
  [0.8, 0, { drawn: 1, month: 12, move: 5.2 }],
  [6, 0, { ended: true }],
  [6.5, 1],
  [6.9, 1, { drawn: 2, move: 0.8 }],
  [7, 1, { month: 18, move: 4.4 }],
  [7.7, 1, { ended: false }],
  [8.1, 1, { drawn: 3, move: 0.8 }],
  [12.5, 2],
  [12.9, 2, { drawn: 4, move: 0.8 }],
  [14.1, 2, { drawn: 5, move: 0.8 }],
  [18, 3],
  [18.3, 3, { month: ECONOMY_LINKS.months, move: 6.2 }],
  [18.4, 3, { drawn: 6, move: 0.8 }],
  [19.6, 3, { drawn: 7, move: 0.8 }],
  [20.8, 3, { drawn: 8, move: 0.8 }],
  [21.6, 3, { drawn: 9, move: 0.8 }],
);

/** O dólar da partida: um fone de US$ 100 com o prêmio de risco 3 pontos acima e o juro real 2 pontos acima. */
export const EXCHANGE = {
  price: 500,
  premium: 3,
  realRate: 2,
  dollarPerPremium: 0.04,
  dollarPerRealRate: 0.02,
  /** Pontos de IPCA por ponto de alta do dólar em 12 meses. */
  passThrough: 0.07,
  stocksPerPremium: 0.029,
  amount: 10_000,
} as const;

/** Tudo o que a cena mostra num mês: o risco sobe do mês 3 ao 6, o juro real age até o 9 e as compras sentem até o 21. */
export function exchangeAt(month: number) {
  const premium = clampUnit((month - 3) / 3) * EXCHANGE.premium;
  const realRate = clampUnit((month - 6) / 3) * EXCHANGE.realRate;
  // O vaivém da história, que passa por R$ 500 a cada três meses
  const history =
    EXCHANGE.price + (8 * Math.sin(month * 1.5) + 4 * Math.sin(month * 3.7)) * Math.sin((Math.PI * month) / 3) ** 2;
  const move = EXCHANGE.dollarPerPremium * premium - EXCHANGE.dollarPerRealRate * realRate;
  const dollar = EXCHANGE.amount * (Math.exp(move) - 1);
  const passed = piecewise([9, 12, 15, 18, 21], [0, 0.15, 0.5, 0.85, 1], month);
  return {
    premium,
    realRate,
    history,
    price: history * Math.exp(move),
    stocks: EXCHANGE.amount * (Math.exp(-EXCHANGE.stocksPerPremium * premium) - 1),
    dollar,
    purchases: EXCHANGE.passThrough * dollar * passed,
  };
}

/** `force`: a seta que age na etiqueta, 1 para cima e −1 para baixo. `seal`: a frase em cena. */
export const EXCHANGE_TIMELINE = storyline(
  { month: 0, force: 0, seal: 0 },
  [0, 0],
  [0.2, 0, { month: 3, move: 4.5 }],
  [5.5, 1],
  [6.1, 1, { force: 1 }],
  [6.3, 1, { month: 6, move: 2.8 }],
  [8.9, 1, { seal: 1 }],
  [12, 2, { force: 0, seal: 0 }],
  [12.6, 2, { force: -1 }],
  [12.8, 2, { month: 9, move: 2.8 }],
  [15.4, 2, { seal: 2 }],
  [18.5, 3, { force: 0, seal: 0 }],
  [19.1, 3, { month: 21, move: 4 }],
  [19.7, 3, { seal: 3 }],
);

/** A conta do governo: a dívida de 80% para 100% do PIB em quatro anos, contada para cada R$ 100 de imposto. */
export const PUBLIC_DEBT = {
  /** R$ bilhões por mês. */
  taxes: 113,
  spending: 117,
  interest: { before: 53, after: 70 },
  firstYear: 2024,
  /** Dívida em % do PIB no fim de cada ano; o quarto é o de hoje. */
  ratios: [75, 76.7, 78.3, 80, 84.6, 89.5, 94.7, 100],
  today: 3,
  limit: RISK_PREMIUM_FLOOR,
  amount: 10_000,
  /** Taxa do Prefixado novo sem o prêmio de risco. */
  rate: 0.1,
  fixedYears: 5,
  stocksPerPremium: 0.029,
} as const;

/** A conta de R$ 10 mil quando o prêmio vai do de hoje até `premium`. */
export function debtPocket(premium: number) {
  const { amount, rate, fixedYears, stocksPerPremium, ratios, today } = PUBLIC_DEBT;
  const now = riskPremium(ratios[today]);
  return {
    fixed: amount * ((1 + rate + now / 100) / (1 + rate + premium / 100)) ** fixedYears,
    stocks: amount * Math.exp(-stocksPerPremium * (premium - now)),
    loanExtra: (amount * (premium - now)) / 100,
    treasury: amount * (rate + premium / 100),
  };
}

export function publicDebtExample() {
  const { taxes, spending, interest, ratios, today } = PUBLIC_DEBT;
  const per100 = (value: number) => Math.round((value / taxes) * 100);
  // O gasto fecha a soma da conta: o total de saídas é arredondado junto
  const spent = per100(spending + interest.before) - per100(interest.before);
  return {
    spent,
    interest: { before: per100(interest.before), after: per100(interest.after) },
    premium: { before: riskPremium(ratios[today]), after: riskPremium(ratios.at(-1)!) },
    pocket: debtPocket(riskPremium(ratios.at(-1)!)),
  };
}

/**
 * `lines`: linhas da conta do governo na tela. `years`: colunas em pé. `premiums`: colunas com o prêmio escrito.
 * `interest`: os juros subindo (0 a 1). `flight`: o prêmio subindo até a sua conta. `pocket`: linhas já recalculadas.
 */
export const PUBLIC_DEBT_TIMELINE = storyline(
  { lines: 0, years: 0, premiums: 0, interest: 0, flight: 0, pocket: 0, seal: 0 },
  [0, 0],
  [0.2, 0, { years: 1 }],
  [0.4, 0, { years: 2, lines: 1 }],
  [0.7, 0, { years: 3 }],
  [0.95, 0, { years: 4 }],
  [1.35, 0, { lines: 2 }],
  [2.3, 0, { lines: 3 }],
  [3.25, 0, { lines: 4 }],
  [6, 1],
  [6.5, 1, { years: 5 }],
  [6.8, 1, { seal: 1 }],
  [7.65, 1, { years: 6 }],
  [8.8, 1, { years: 7 }],
  [9.95, 1, { years: 8 }],
  [12.5, 2, { seal: 0 }],
  [13, 2, { premiums: 1 }],
  [13.1, 2, { seal: 2, interest: 1, move: 4 }],
  [13.45, 2, { premiums: 2 }],
  [13.9, 2, { premiums: 3 }],
  [14.35, 2, { premiums: 4 }],
  [14.8, 2, { premiums: 5 }],
  [15.25, 2, { premiums: 6 }],
  [15.7, 2, { premiums: 7 }],
  [16.15, 2, { premiums: 8 }],
  [19, 3, { seal: 0 }],
  [19.6, 3, { flight: 1, move: 1.1 }],
  [20.8, 3, { flight: 2, pocket: 4, move: 3.6 }],
);

/** Três medidas enviadas em março de 2027. Os tempos são meses contados de 1º de março. */
export const MEASURES = {
  sent: 0.3,
  voted: 0.98,
  live: 3.95,
  /** Arrecadação a mais (ou a menos) por ano, em R$ bilhões. */
  consumption: 60,
  corporate: 12,
  welfare: -37,
  /** Quanto a bolsa cai com 5 pontos a mais no imposto das empresas. */
  stocksDrop: 0.06,
  amount: 10_000,
} as const;

/** Quanto R$ 10 mil de compras já encareceram com o imposto do consumo, `month` meses depois de ele valer. */
export const consumptionCost = (month: number) => 100 * clampUnit(month / 12);

/** O mesmo para o auxílio: enche em 6 meses e perde metade da força a cada 12. */
export function welfareCost(month: number) {
  if (month <= 0) return 0;
  if (month < 6) return ((25 / 12) * month * month) / 12;
  return 6.25 + (25 / Math.LN2) * (1 - 0.5 ** ((month - 6) / 12));
}

export function measuresExample() {
  const { consumption, corporate, welfare, stocksDrop, amount } = MEASURES;
  return {
    revenue: consumption + corporate + welfare,
    stocks: Math.round(amount * (Math.exp(-stocksDrop) - 1)),
    firstYear: Math.round(consumptionCost(12) + welfareCost(12)),
  };
}

/**
 * `papers`: medidas na mesa. `stamp`: 1 enviada, 2 aprovada, 3 valendo. `month`: o dia no calendário.
 * `span`: quantos meses o calendário mostra. `effect`: a queda das ações quando a medida vale (0 a 1).
 */
export const MEASURES_TIMELINE = storyline(
  { papers: 0, stamp: 0, month: 0, span: 6, effect: 0, seal: false },
  [0, 0],
  [0.2, 0, { papers: 1 }],
  [0.55, 0, { papers: 2 }],
  [0.6, 0, { month: MEASURES.sent, move: 1.8 }],
  [0.9, 0, { papers: 3 }],
  [2.3, 0, { stamp: 1 }],
  [3.2, 0, { month: MEASURES.voted, move: 1.2 }],
  [4.5, 0, { stamp: 2 }],
  [6, 1],
  [6.4, 1, { month: MEASURES.live, move: 3.6 }],
  [7.4, 1, { seal: true }],
  [9.9, 1, { effect: 1, move: 0.7 }],
  [10.1, 1, { stamp: 3 }],
  [12, 2, { seal: false, span: 34, move: 1.3 }],
  [13.4, 2, { month: MEASURES.live + 12, move: 4.2 }],
  [19.5, 3],
  [19.9, 3, { month: 34, move: 4.6 }],
);

/** Pesquisas: a intenção em 100 entrevistados, a margem e o 2º turno sem a PRL. */
export const POLLS = {
  shares: { upr: 33, fds: 32, prl: 23 },
  undecided: 12,
  margin: 3,
  /** O número achado no trecho da margem. */
  found: 30,
  /** Os dois partidos do empate técnico. */
  tie: { upr: 36, fds: 33 },
  /** Para onde vão os votos da PRL no 2º turno. */
  transfer: { upr: 10, fds: 8, undecided: 5 },
} as const;

export function pollsExample() {
  const { shares, undecided, margin, found, tie, transfer } = POLLS;
  const decided = 100 - undecided;
  const range = (share: number) => [share - margin, share + margin] as const;
  return {
    decided,
    valid: {
      upr: (shares.upr / decided) * 100,
      fds: (shares.fds / decided) * 100,
      prl: (shares.prl / decided) * 100,
    },
    found: range(found),
    tie: { upr: range(tie.upr), fds: range(tie.fds) },
    second: {
      upr: shares.upr + transfer.upr,
      fds: shares.fds + transfer.fds,
      undecided: undecided + transfer.undecided,
    },
  };
}

/** `shown`: entrevistados na tela. `valid`: os indecisos saem da conta. `split`: os votos da PRL se dividem. */
export const POLLS_TIMELINE = storyline(
  { shown: 0, valid: false, band: false, split: false, seal: false },
  [0, 0],
  [0.3, 0, { shown: 100, move: 2.4 }],
  [6, 1],
  [7, 1, { valid: true }],
  [11.5, 2, { valid: false }],
  [13, 2, { band: true }],
  [18.5, 3],
  [20.4, 3, { seal: true }],
  [25, 4, { seal: false }],
  [26.2, 4, { split: true }],
  [28.6, 4, { seal: true }],
);

/** Cadeiras: 100 votos, quatro partidos e a barreira de 5 em 100. */
export const SEATS = {
  chairs: 101,
  barrier: 5,
  votes: { own: 40, mnv: 30, aci: 26, upr: 4 },
} as const;

export type SeatParty = keyof typeof SEATS.votes;

/** A ordem de entrega: cada cadeira vai para a maior fatia, votos ÷ (cadeiras + 1), entre quem passou da barreira. */
export function seatOrder() {
  const { chairs, barrier, votes } = SEATS;
  const parties = Object.keys(votes) as SeatParty[];
  const total = parties.reduce((sum, party) => sum + votes[party], 0);
  const eligible = parties.filter((party) => (votes[party] / total) * 100 >= barrier);
  const won: Record<SeatParty, number> = { own: 0, mnv: 0, aci: 0, upr: 0 };
  return Array.from({ length: chairs }, () => {
    const next = eligible.reduce((best, party) =>
      votes[party] / (won[party] + 1) > votes[best] / (won[best] + 1) ? party : best,
    );
    won[next] += 1;
    return next;
  });
}

/** Quantos votos cada cadeira custou no fim, somados os partidos que passaram da barreira. */
export function votesPerSeat() {
  const order = new Set(seatOrder());
  const counted = [...order].reduce((sum, party) => sum + SEATS.votes[party], 0);
  return counted / SEATS.chairs;
}

/** `given`: cadeiras entregues. `ask`: a cadeira em pergunta. `barrier`: a régua da barreira em cena. */
export const SEATS_TIMELINE = storyline(
  { given: 0, ask: 0, barrier: false },
  [0, 0],
  [1.2, 0, { barrier: true }],
  [6.5, 1],
  [9.1, 1, { given: 1 }],
  [11.6, 1, { given: 2 }],
  [13.9, 1, { given: 3 }],
  [15.3, 1, { ask: 4 }],
  [16.2, 2],
  [19.6, 2, { given: 4, ask: 0 }],
  [21.4, 2, { ask: 5 }],
  [23, 3],
  [27.6, 3, { given: 5, ask: 0 }],
  [29.4, 3, { given: SEATS.chairs, move: 4.4 }],
);

/** Afinidade: o voto dos investidores entre o seu partido e o rival, pelo saldo de cada um. */
export const VOTER_AFFINITY = {
  start: 20,
  flags: [
    { label: "Mercado livre", points: 12 },
    { label: "Estabilidade", points: 6 },
    { label: "Poupador", points: 6 },
  ],
  /** Rejeição de cada promessa quebrada, e a do trecho em que ela passa do apoio. */
  broken: 8,
  sunk: 52,
  /** Apoio somado por R$ 8 mil e, depois, pelo dobro da verba. */
  campaign: [1.4, 0.6],
  undecided: 15,
  rival: { support: 43, rejection: 2 },
} as const;

export function voterAffinityShares(flags: number, rejection: number, campaign: number) {
  const { start, undecided, rival } = VOTER_AFFINITY;
  const support =
    VOTER_AFFINITY.flags.slice(0, flags).reduce<number>((sum, flag) => sum + flag.points, start) +
    VOTER_AFFINITY.campaign.slice(0, campaign).reduce<number>((sum, points) => sum + points, 0);
  const own = Math.max(0, support - rejection);
  const other = rival.support - rival.rejection;
  const total = own + other + undecided;
  const voters = { own: Math.round((own / total) * 100), rival: Math.round((other / total) * 100) };
  return {
    support,
    own: support - rejection,
    other,
    voters: { ...voters, undecided: 100 - voters.own - voters.rival },
  };
}

/** `flags`: bandeiras na coluna. `rejection`: pontos sobre o apoio. `campaign`: parcelas de verba somadas. */
export const VOTER_AFFINITY_TIMELINE = storyline(
  { shown: false, flags: 0, rejection: 0, campaign: 0 },
  [0, 0],
  [1.6, 0, { shown: true }],
  [3.4, 0, { flags: 1 }],
  [4.9, 0, { flags: 2 }],
  [6.2, 0, { flags: 3 }],
  [8.6, 1],
  [9.8, 1, { rejection: VOTER_AFFINITY.broken, move: 0.8 }],
  [11.8, 1, { rejection: 2 * VOTER_AFFINITY.broken, move: 0.8 }],
  [15.8, 2],
  [17.4, 2, { campaign: 1 }],
  [20, 2, { campaign: 2 }],
  [23, 3],
  [24.4, 3, { rejection: VOTER_AFFINITY.sunk, move: 2.2 }],
);

/** Promessas, capital e legado: 28 cadeiras num mandato de 48 meses. */
export const PROMISES_CAPITAL = {
  seats: 28,
  months: 48,
  approval: 60,
  lateApproval: 40,
  lateFrom: 36,
  floor: 40,
  legacyPerPoint: 0.05,
  salary: 8_000,
  /** Apoio prometido, rejeição de partida e o que a promessa vale no fim. */
  gain: 6,
  rejection: 9,
  loyalty: 4.5,
  swing: 12,
  keptCapital: 100,
} as const;

const promisesApprovals = () =>
  Array.from({ length: PROMISES_CAPITAL.months }, (_, month) =>
    month < PROMISES_CAPITAL.lateFrom ? PROMISES_CAPITAL.approval : PROMISES_CAPITAL.lateApproval,
  );

/** Capital e legado somados até o mês `months`; no impeachment a presidência rende metade e o legado se perde. */
export function promisesTotals(months: number, fallen = false) {
  const data = PROMISES_CAPITAL;
  const elapsed = promisesApprovals().slice(0, months);
  const presidency = elapsed.reduce((sum, value) => sum + value, 0) * (fallen ? 0.5 : 1);
  const legacy = elapsed.reduce((sum, value) => sum + data.legacyPerPoint * Math.max(0, value - data.floor), 0);
  return { capital: data.seats * elapsed.length + presidency, salaries: fallen ? 0 : Math.round(legacy) };
}

export function promisesExample() {
  const data = PROMISES_CAPITAL;
  const { capital, salaries } = promisesTotals(data.months);
  const yieldWith = (rejection: number) => data.gain * (1 - rejection / 100);
  const broken = data.rejection + data.swing;
  const kept = Math.max(0, data.rejection - data.swing);
  return {
    approvals: promisesApprovals(),
    support: yieldWith(data.rejection),
    capital,
    impeached: promisesTotals(data.months, true).capital,
    salaries,
    legacy: salaries * data.salary,
    kept: { rejection: kept, next: yieldWith(kept) },
    broken: { rejection: broken, next: yieldWith(broken) },
  };
}

/** `months`: meses de mandato desenhados. `settle`: o balanço da promessa. `fallen`: o impeachment. */
export const PROMISES_TIMELINE = storyline(
  { months: 0, promise: false, settle: false, fallen: false, floor: false },
  [0, 0],
  [0.4, 0, { promise: true }],
  [6, 1],
  [6.4, 1, { months: PROMISES_CAPITAL.months, move: 5.6 }],
  [12.2, 1, { floor: true }],
  [14.5, 2, { floor: false }],
  [15.2, 2, { settle: true }],
  [21.5, 3],
  [22.4, 3, { fallen: true }],
);

/** A base do governo: a bancada própria, a aliada e a chance de cada deputado dela desobedecer. */
export const CONGRESS = {
  seats: 101,
  majority: 51,
  impeachment: 68,
  own: 33,
  ally: 24,
  defection: 1 / 12,
  /** Cadeiras que desobedecem em cada votação mostrada no último passo, e a ordem em que se levantam. */
  samples: { kept: 2, narrow: 6, lost: 8 },
  defectors: [5, 38, 17, 50, 28, 11, 23, 44],
} as const;

export function congressExample() {
  const { majority, own, ally, defection } = CONGRESS;
  const base = own + ally;
  // Os que devem desobedecer, arredondados para cima em cada bancada
  const expected = Math.ceil(own * defection) + Math.ceil(ally * defection);
  // Cada deputado decide sozinho: a chance de `count` desobedecerem é binomial
  const exactly: number[] = [];
  for (let count = 0, odds = (1 - defection) ** base; count <= base; count++) {
    exactly.push(odds);
    odds *= ((base - count) / (count + 1)) * (defection / (1 - defection));
  }
  const atMost = (count: number) => exactly.slice(0, count + 1).reduce((sum, odds) => sum + odds, 0);
  const passChance = atMost(base - majority);
  // De cada 100 votações: as que ficam na faixa prevista, as que passam e as que caem
  const inRange = Math.round(atMost(expected) * 100);
  const passed = Math.round(passChance * 100);
  return {
    base,
    slack: base - majority,
    expected,
    low: base - expected,
    passChance,
    inRange,
    narrow: passed - inRange,
    passed,
    failed: 100 - passed,
  };
}

/**
 * `lit`: bancadas acesas (1 a própria, 2 com os aliados). `out`: desobedientes. `forecast`: o placar
 * previsto. `grid` e `tally`: as 100 votações em cena e quantas já caíram.
 */
export const CONGRESS_TIMELINE = storyline(
  { lit: 0, slack: false, vote: false, out: 0, forecast: false, grid: false, tally: 0 },
  [0, 0],
  [5, 1],
  [5.5, 1, { lit: 1 }],
  [7, 1, { lit: 2 }],
  [8.2, 1, { slack: true }],
  [10.5, 2, { vote: true, slack: false }],
  [11.5, 2, { out: 5, move: 1.1 }],
  [16.5, 3],
  [17.3, 3, { forecast: true }],
  [22, 4, { forecast: false, out: CONGRESS.samples.kept }],
  [24.6, 4, { out: CONGRESS.samples.narrow }],
  [26.4, 4, { out: CONGRESS.samples.lost }],
  [28.2, 4, { grid: true }],
  [28.4, 4, { tally: 100, move: 2 }],
);

/** Emendas: um aliado de 24 deputados, a emenda e a obra em Energia e a carteira do presidente. */
export const AMENDMENTS = {
  deputies: 24,
  /** Preço anual de um deputado aliado, em fração do PIB. */
  pricePerDeputy: 0.00005,
  gdp: 7.4e12,
  campaignPerPoint: 4_096,
  months: 6,
  amendmentGain: 0.036,
  workGain: 0.03,
  portfolio: 10_000,
  sectorShare: 0.3,
  penaltyPerShare: 6,
  /** Mês em que o acordo começa, contado de janeiro. */
  startMonth: 2,
} as const;

export function amendmentsExample() {
  const data = AMENDMENTS;
  const invested = data.portfolio * data.sectorShare;
  return {
    monthly: (data.deputies * data.pricePerDeputy * data.gdp) / 12,
    invested,
    amendment: invested * data.amendmentGain,
    work: invested * data.workGain,
    penalty: data.sectorShare * data.penaltyPerShare,
  };
}

/** `paid`: a emenda contada. `yes`, `support`, `campaign`: o que o aliado dá e ganha. `months` e `work`: meses de alta. */
export const AMENDMENTS_TIMELINE = storyline(
  { paid: 0, yes: false, support: false, campaign: false, months: 0, work: 0, hit: 0, favored: false },
  [0, 0],
  [0.8, 0, { paid: 1, move: 1.4 }],
  [5.5, 1],
  [6.1, 1, { yes: true }],
  [7.2, 1, { support: true }],
  [8.4, 1, { campaign: true }],
  [11.5, 2],
  [12.5, 2, { months: AMENDMENTS.months, move: 3.6 }],
  [18.5, 3],
  [19.5, 3, { work: AMENDMENTS.months, move: 2.6 }],
  [20.9, 3, { hit: 1, move: 1.2 }],
  [22.2, 3, { favored: true }],
);

/** Estatais: uma distribuidora de combustível de R$ 100 bi, em que o jogador tem R$ 10 mil. */
export const STATE_COMPANY = {
  value: 100e9,
  profit: 8e9,
  government: 0.51,
  stake: 10_000,
  payouts: [
    { label: "Reinvestir", share: 0.25 },
    { label: "Normal", share: 0.5 },
    { label: "Espremer", share: 0.8 },
  ],
  /** Preço segurado, em %, e o que cada 1% corta do lucro e tira do índice. */
  hold: 10,
  profitPerPoint: 1.5,
  indexWeight: 0.05,
  months: 12,
  /** Preço da ação depois de 4 anos na política Espremer, sobre o de antes. */
  squeezed: 0.9613,
} as const;

export function stateCompanyExample(hold: number) {
  const { value, profit, government, stake, payouts, profitPerPoint, indexWeight, months } = STATE_COMPANY;
  const factor = 1 - (hold * profitPerPoint) / 100;
  const normal = payouts[1].share;
  return {
    stake: stake * factor,
    dividends: payouts.map(({ share }) => (stake / value) * profit * share * factor),
    treasury: profit * factor * normal * government,
    inflation: hold * indexWeight,
    monthly: (hold * indexWeight) / months,
  };
}

/** `policies`: as três políticas em cena. `hold`: o preço segurado. `months`: meses na inflação. */
export const STATE_COMPANY_TIMELINE = storyline(
  { policies: false, seal: false, hold: 0, months: 0, released: false },
  [0, 0],
  [5.5, 1],
  [6.2, 1, { policies: true }],
  [9, 1, { seal: true }],
  [12, 2, { seal: false, policies: false }],
  [12.8, 2, { hold: STATE_COMPANY.hold, move: 1.4 }],
  [14.4, 2, { months: STATE_COMPANY.months, move: 3.6 }],
  [19, 3],
  [20.2, 3, { hold: 0, move: 1.2, released: true }],
);

/** Fundar, vender e aportar: a dívida contada desde antes da fundação, em R$ bi. */
export const SOVEREIGN = {
  size: 100,
  government: 0.51,
  market: 10.3,
  offer: 11,
  sale: 56,
  deposit: 10,
  /** Retorno ilustrativo do fundo ao Tesouro. */
  returned: 0.4,
  /** Empurrão ao PIB, em fração ao ano por raiz do bilhão. */
  boostPerRoot: 0.000075,
  ceiling: 0.2,
  waitDays: 90,
} as const;

export function sovereignExample() {
  const { size, market, offer, sale, deposit, returned, boostPerRoot } = SOVEREIGN;
  return {
    boost: boostPerRoot * Math.sqrt(size) * 100,
    premium: offer / market - 1,
    debt: [0, size, size - sale, size - sale + deposit, size - sale + deposit - returned] as const,
  };
}

/** `stage`: 0 antes, 1 fundada, 2 vendida, 3 aporte no fundo, 4 retorno ao Tesouro. `vote`: o Congresso em cena. */
export const SOVEREIGN_TIMELINE = storyline(
  { stage: 0, vote: false, seal: false },
  [0, 0],
  [0.6, 0, { stage: 1 }],
  [6.5, 1],
  [6.9, 1, { vote: true }],
  [8.2, 1, { stage: 2 }],
  [12.5, 2],
  [15.4, 2, { stage: 3 }],
  [17, 2, { seal: true }],
  [20, 3, { seal: false }],
  [21, 3, { stage: 4 }],
);

// Trilha Profissão: contas e linhas do tempo das cenas

const BASE_SALARY = 8_000;

export const PROFESSION_INCOME = {
  salary: BASE_SALARY,
  professions: [
    { id: "public", name: "Servidor", factor: 0.95 },
    { id: "clt", name: "CLT", factor: 1 },
    { id: "bank", name: "Bancário", factor: 1.1 },
    { id: "freelance", name: "Autônomo", factor: 1.4 },
  ],
  inflation: 0.04,
  raise: 0.01,
  extraTax: 0.05,
  years: 10,
} as const;

/**
 * A renda do Servidor ano a ano. `raiseShare` é a fração do reajuste acima da inflação que vale (de 0 a 1) e
 * `tax` a do imposto extra: os dois mudam aos poucos na cena.
 */
export function professionIncomeExample(raiseShare = 1, tax = 0) {
  const { salary, professions, inflation, raise, extraTax, years } = PROFESSION_INCOME;
  const start = salary * professions[0].factor;
  const timeline = Array.from({ length: years }, (_, year) => {
    const income = start * (1 + inflation + raise * raiseShare) ** year;
    const lost = income * extraTax * tax;
    return { income, price: start * (1 + inflation) ** year, net: income - lost, lost };
  });
  const second = timeline[1]!;
  return {
    start,
    cut: start - salary,
    inflationGain: start * inflation,
    raiseGain: start * raise * raiseShare,
    taxLoss: second.lost,
    second,
    timeline,
    ahead: timeline[years - 1]!.income - timeline[years - 1]!.price,
  };
}

export const PROFESSION_INCOME_TIMELINE = storyline(
  { grow: 0, picked: false, yearly: false, years: 1, tax: 0, raise: 1, seal: 0 },
  [0, 0],
  [0.4, 0, { grow: 1, move: 1.6 }],
  [2.5, 0, { picked: true, seal: 1 }],
  [6, 1, { yearly: true, seal: 0 }],
  [6.8, 1, { years: 2, move: 0.6 }],
  [8.4, 1, { years: 10, move: 2.6 }],
  [11.2, 1, { seal: 2 }],
  [13, 2, { seal: 0 }],
  [14, 2, { tax: 1, move: 1 }],
  [15.4, 2, { seal: 3 }],
  [18, 3, { tax: 0, seal: 0, move: 0.6 }],
  [18.8, 3, { raise: 0, move: 1.6 }],
  [20.6, 3, { seal: 4 }],
);

export const LIFE_RISKS = {
  salary: BASE_SALARY,
  expenses: 5_000,
  start: 2_000,
  /** Índice do mês sem salário (abril). */
  layoffMonth: 3,
  /** Índice do mês do imprevisto de saúde (julho). */
  healthMonth: 6,
  healthMonths: 2,
  overtimeRate: 0.25,
  layoffYearlyChance: 0.075,
  neutralUnemployment: 0.09,
  unemployment: [0.055, 0.09, 0.18],
} as const;

interface LifeRisks {
  /** Quanto de cada evento vale, de 0 a 1: a cena o faz entrar aos poucos. */
  layoff?: number;
  health?: number;
  overtime?: number;
}

/** O caixa ao fim de cada mês de um ano, com os eventos ligados. */
export function lifeCash({ layoff = 0, health = 0, overtime = 0 }: LifeRisks = {}) {
  const { salary, expenses, start, layoffMonth, healthMonth, healthMonths, overtimeRate } = LIFE_RISKS;
  const bill = expenses * healthMonths;
  return Array.from({ length: 12 }, (_, month) => {
    let cash = start + (salary - expenses) * (month + 1);
    if (month >= layoffMonth) cash -= salary * layoff;
    if (month >= healthMonth) {
      // A hora extra paga a mais dali em diante e dobra a conta da saúde
      cash -= bill * health;
      cash += overtime * (salary * overtimeRate * (month - healthMonth + 1) - bill * health);
    }
    return cash;
  });
}

export function lifeRisksExample() {
  const { salary, expenses, healthMonths, layoffYearlyChance, neutralUnemployment, unemployment } = LIFE_RISKS;
  const health = expenses * healthMonths;
  return {
    saved: salary - expenses,
    health,
    overtimeHealth: health * 2,
    reserve: salary + health,
    calm: lifeCash(),
    worst: lifeCash({ layoff: 1, health: 1, overtime: 1 }),
    // A chance de demissão acompanha o desemprego da partida sobre o neutro
    odds: unemployment.map((rate) => ({
      rate,
      inHundred: Math.round(layoffYearlyChance * (rate / neutralUnemployment) * 100),
    })),
  };
}

export const LIFE_RISKS_TIMELINE = storyline(
  { months: 0, layoff: 0, health: 0, overtime: 0, odds: false, exempt: false, seal: 0 },
  [0, 0],
  [0.4, 0, { months: 12, move: 3.6 }],
  [4.2, 0, { seal: 1 }],
  [6, 1, { seal: 0 }],
  [7, 1, { layoff: 1, move: 1 }],
  [8.2, 1, { seal: 2 }],
  [9, 1, { odds: true }],
  [12, 2, { odds: false, seal: 0 }],
  [12.8, 2, { health: 1, move: 1 }],
  [13.9, 2, { seal: 3 }],
  [15.6, 2, { overtime: 1, seal: 0, move: 1.2 }],
  [16.9, 2, { seal: 4 }],
  [19, 3, { overtime: 0, seal: 0, move: 0.8 }],
  [20, 3, { exempt: true, layoff: 0, move: 1.2 }],
  [21.3, 3, { seal: 5 }],
);

export const SECTOR_CAREER = {
  salary: BASE_SALARY,
  bankSalary: 8_800,
  entry: 0.85,
  /** Meses de casa até levar a renda inteira do setor. */
  fullAt: 12,
  moveShare: 0.5,
  study: { months: 6, share: 0.8, pass: 0.18 },
  /** Meses em que ele muda: a troca para o banco, a volta ao CLT e o começo do estudo. */
  toBank: 14,
  back: 31,
  studyFrom: 37,
  months: 42,
} as const;

export type SectorMonthKind = "clt" | "move" | "bank" | "study";

/** A renda do Administrador com `served` meses de casa no setor. */
function sectorPay(salary: number, served: number) {
  const { entry, fullAt } = SECTOR_CAREER;
  return salary * (entry + ((1 - entry) * Math.min(fullAt, served)) / fullAt);
}

/** A carreira mês a mês e a experiência guardada em cada setor. */
export function sectorCareerExample() {
  const { salary, bankSalary, moveShare, study, toBank, back, studyFrom, months, fullAt } = SECTOR_CAREER;
  const served = { clt: 0, bank: 0 };
  const career = Array.from({ length: months }, (_, index) => {
    const month = index + 1;
    let kind: SectorMonthKind;
    let income: number;
    if (month === toBank || month === back) {
      // O mês da troca paga uma parte da renda do setor que ele está deixando
      kind = "move";
      income =
        sectorPay(month === toBank ? salary : bankSalary, month === toBank ? served.clt : served.bank) * moveShare;
    } else if (month >= studyFrom) {
      kind = "study";
      income = salary * study.share;
    } else {
      kind = month > toBank && month < back ? "bank" : "clt";
      income = sectorPay(kind === "bank" ? bankSalary : salary, served[kind]);
      served[kind] += 1;
    }
    return { month, kind, income, served: { ...served } };
  });
  // Quantos meses, contando o da troca, até o ganho acumulado alcançar o de ter ficado
  let balance = 0;
  let payback = 0;
  for (let month: number = toBank; month < back && payback === 0; month++) {
    balance += career[month - 1]!.income - sectorPay(salary, month - 1);
    if (balance >= 0) payback = month - toBank + 1;
  }
  return {
    career,
    first: career[0]!.income,
    step: career[1]!.income - career[0]!.income,
    moveToBank: career[toBank - 1]!.income,
    moveBack: career[back - 1]!.income,
    payback,
    studyLoss: (salary - salary * study.share) * study.months,
    fullAt,
  };
}

export const SECTOR_TIMELINE = storyline(
  { month: 0, seal: 0 },
  [0, 0],
  [0.4, 0, { month: 13, move: 3.8 }],
  [4.3, 0, { seal: 1 }],
  [6, 1, { seal: 0 }],
  [6.5, 1, { month: 14, move: 0.4 }],
  [7.1, 1, { seal: 2 }],
  [8, 1, { month: 30, move: 3.2 }],
  [11.4, 1, { seal: 3 }],
  [13.5, 2, { seal: 0 }],
  [14, 2, { month: 31, move: 0.4 }],
  [15.3, 2, { month: 36, move: 1.6 }],
  [17, 2, { seal: 4 }],
  [19, 3, { seal: 0 }],
  [19.5, 3, { month: 42, move: 2.1 }],
  [21.8, 3, { seal: 5 }],
);

export const CLT_REGIME = {
  salary: BASE_SALARY,
  deposit: 0.08,
  yearly: 0.03,
  /** TR do ano: perto de zero. */
  tr: 0.0029,
  overtimeRate: 0.25,
  fine: 0.4,
  health: 10_000,
  healthMultiple: 2,
  cash: 15_000,
  months: 60,
  cdiYearly: 0.12,
} as const;

/** O FGTS e o caixa de quem é CLT: o mesmo depósito guardado no fundo e no CDI. */
export function cltRegimeExample() {
  const { salary, deposit, yearly, tr, overtimeRate, fine, health, healthMultiple, cash, months, cdiYearly } =
    CLT_REGIME;
  const monthly = ((1 + yearly) * (1 + tr)) ** (1 / 12) - 1;
  const cdiMonthly = (1 + cdiYearly) ** (1 / 12) - 1;
  const balance = [0];
  let cdi = 0;
  for (let month = 1; month <= months; month++) {
    balance.push(balance[month - 1]! * (1 + monthly) + salary * deposit);
    cdi = cdi * (1 + cdiMonthly) + salary * deposit;
  }
  const overtimePay = salary * overtimeRate;
  // O mês com hora extra deposita também sobre ela
  const fund = balance[months]! * (1 + monthly) + (salary + overtimePay) * deposit;
  const bill = health * healthMultiple;
  const fineValue = fund * fine;
  const atCdi = Math.round(cdi / 100) * 100;
  return {
    monthlyDeposit: salary * deposit,
    overtimePay,
    balance,
    atCdi,
    cdiGap: atCdi - Math.round(balance[months]!),
    fund,
    fine: fineValue,
    bill,
    cash,
    cashAfterBill: cash - bill,
    released: fund + fineValue,
    cashAfterRelease: cash - bill + fund + fineValue,
  };
}

export const CLT_TIMELINE = storyline(
  { month: 0, cdi: false, overtime: 0, health: 0, cut: false, fired: false, fine: 0, open: 0, seal: 0 },
  [0, 0],
  [0.6, 0, { month: 12, move: 4.4 }],
  [2.4, 0, { seal: 1 }],
  [6.5, 1, { seal: 0 }],
  [6.9, 1, { month: 60, move: 3.2 }],
  [10.3, 1, { cdi: true }],
  [12.5, 2, { cdi: false }],
  [12.9, 2, { overtime: 1, move: 0.6 }],
  [14.7, 2, { health: 1, move: 0.9 }],
  [15.4, 2, { seal: 2 }],
  [17.3, 2, { overtime: 0, cut: true, seal: 3, move: 0.5 }],
  [20, 3, { seal: 0 }],
  [20.5, 3, { fired: true }],
  [21.6, 3, { fine: 1, move: 0.9 }],
  [23, 3, { open: 1, move: 1.5 }],
  [24.5, 3, { seal: 4 }],
);

export const BANK_EMPLOYEE = {
  salary: 8_800,
  neutralSelic: 12,
  /** Quanto a renda anda a cada ponto de Selic. */
  perPoint: 0.04,
  years: 3,
  housePremium: 1,
  selic: [8, 16],
} as const;

/** A renda por mês, para uma Selic em % ao ano. */
export function bankIncome(selic: number) {
  const { salary, neutralSelic, perPoint } = BANK_EMPLOYEE;
  return salary * Math.min(2, Math.max(0.5, 1 + perPoint * (selic - neutralSelic)));
}

/**
 * O Tesouro prefixado de 3 anos, em % ao ano, sem prêmio de risco e com IPCA de 4,5%: a Selic do dia pesa
 * 2,5 / 5,5, a taxa longa (9%) pesa o resto, e o prazo soma 0,45.
 */
export function prefixedRate(selic: number) {
  const weight = 2.5 / 5.5;
  return weight * (selic - 1) + (1 - weight) * 9 + 0.45;
}

export function houseCdbRate(selic: number) {
  return prefixedRate(selic) + BANK_EMPLOYEE.housePremium;
}

export function bankEmployeeExample(high = 16) {
  const { neutralSelic, years } = BANK_EMPLOYEE;
  const invested = bankIncome(high);
  const grown = (rate: number) => invested * (1 + rate / 100) ** years;
  const treasury = grown(prefixedRate(high));
  const house = grown(houseCdbRate(high));
  return {
    low: neutralSelic,
    high,
    income: bankIncome(neutralSelic),
    highIncome: invested,
    perPoint: bankIncome(neutralSelic + 1) - bankIncome(neutralSelic),
    gain: invested - bankIncome(neutralSelic),
    treasuryLow: prefixedRate(neutralSelic),
    treasuryHigh: prefixedRate(high),
    houseHigh: houseCdbRate(high),
    treasury,
    house,
    treasuryInterest: treasury - invested,
    houseInterest: house - invested,
    extra: Math.round(house) - Math.round(treasury),
  };
}

export const BANK_TIMELINE = storyline(
  { drawn: 0, selic: 12, rates: 0, house: 0, deposit: false, result: 0, bought: false, seal: 0 },
  [0, 0],
  [0.3, 0, { drawn: 1, move: 1 }],
  [1.8, 0, { selic: 16, move: 2.2 }],
  [4.2, 0, { seal: 1 }],
  [6, 1, { seal: 0, selic: 12, move: 0.8 }],
  [6.9, 1, { rates: 1, move: 1 }],
  [8.2, 1, { selic: 16, move: 2.2 }],
  [10.6, 1, { seal: 2 }],
  [11.5, 2, { seal: 0 }],
  [11.8, 2, { house: 1, move: 0.9 }],
  [13.2, 2, { deposit: true, seal: 3 }],
  [14.2, 2, { result: 1, move: 1.6 }],
  [16.1, 2, { seal: 4 }],
  [17.5, 3, { seal: 0 }],
  [18.5, 3, { selic: 12, bought: true, move: 2.2 }],
  [21, 3, { seal: 5 }],
);

export const BROKER_ROOM = {
  rate: 0.0005,
  brokers: 4,
  fixed: 8_400,
  volumes: [20_000_000, 80_000_000],
  volumeScale: 100_000_000,
  report: {
    buy: 40,
    target: 46,
    /** O preço pregão a pregão depois da recomendação: o último toca o alvo. */
    prices: [40, 40.2, 40.1, 41.3, 42.5, 42.3, 43, 41.9, 40.8, 41.1, 40.5, 41.7, 41.6, 43.8, 44.1, 43.7, 45, 46.1],
  },
  score: { hits: 14, decided: 22, chance: 0.5 },
} as const;

/** O salário do Corretor para o volume que a sala negociou. */
export function brokerPay(volume: number) {
  const { rate, brokers, fixed } = BROKER_ROOM;
  const share = (volume * rate) / brokers;
  const commission = Math.min(share, fixed);
  return { share, commission, cut: share - commission, total: fixed + commission };
}

export function brokerRoomExample() {
  const { volumes, score } = BROKER_ROOM;
  const [quiet, busy] = volumes;
  return {
    quiet: brokerPay(quiet),
    busy: brokerPay(busy),
    hitRate: score.hits / score.decided,
    byChance: score.decided * score.chance,
  };
}

export const BROKER_TIMELINE = storyline(
  { volume: 0, split: false, paid: false, capped: false, report: false, path: 0, board: false, dots: 0, seal: 0 },
  [0, 0],
  [0.5, 0, { volume: 20_000_000, move: 1.8 }],
  [2.6, 0, { split: true }],
  [3.6, 0, { paid: true }],
  [4.6, 0, { seal: 1 }],
  [6, 1, { seal: 0 }],
  [6.6, 1, { volume: 80_000_000, move: 2 }],
  [9, 1, { capped: true, seal: 2 }],
  [12, 2, { report: true, seal: 0 }],
  [12.6, 2, { path: 17, move: 3.2 }],
  [16, 2, { seal: 3 }],
  [18, 3, { board: true, seal: 0 }],
  [18.6, 3, { dots: 22, move: 2.2 }],
  [21, 3, { seal: 4 }],
);

export const COMPANY_CAPITAL = {
  profit: 7_200,
  reinvested: 0.3,
  /** Capital que a empresa já tinha antes do mês do exemplo. */
  previous: 35_840,
  /** O rendimento do mês com o PIB em 12 meses em +1,4% e em −1,2%. */
  growth: { gdp: 0.014, monthly: 0.009 },
  slump: { gdp: -0.012, monthly: -0.012 },
  sold: 0.25,
  discount: 0.2,
} as const;

/** O mês do Empreendedor: o lucro dividido, o rendimento do capital, a venda e a queda. */
export function companyCapitalExample() {
  const { profit, reinvested, previous, growth, slump, sold, discount } = COMPANY_CAPITAL;
  const kept = profit * reinvested;
  const capital = previous + kept;
  const paid = profit - kept;
  const yielded = capital * growth.monthly;
  const sale = capital * sold;
  const proceeds = sale * (1 - discount);
  const left = capital - sale;
  const lost = left * -slump.monthly;
  return {
    paid,
    kept,
    capital,
    yielded,
    sale,
    proceeds,
    discounted: sale - proceeds,
    left,
    lost,
    cash: { paid, yielded: paid + yielded, sold: paid + yielded + proceeds },
    shrunk: left - lost,
  };
}

export const CAPITAL_TIMELINE = storyline(
  { split: 0, yielded: 0, sale: 0, slump: 0, seal: 0 },
  [0, 0],
  [1, 0, { split: 1, move: 2 }],
  [3.4, 0, { seal: 1 }],
  [6, 1, { seal: 0 }],
  [7.4, 1, { yielded: 1, move: 1.6 }],
  [9.4, 1, { seal: 2 }],
  [12, 2, { seal: 0 }],
  [13, 2, { sale: 1, move: 1.8 }],
  [15.2, 2, { seal: 3 }],
  [18, 3, { seal: 0 }],
  [19.2, 3, { slump: 1, move: 1.6 }],
  [21, 3, { seal: 4 }],
);

// Cenas desenhadas quadro a quadro: cada trecho corre o relógio da cena de `start` até `until`, em segundos

export const SERVICE_PRICE = {
  market: 150,
  /** O preço do mercado depois de um ano de inflação. */
  marketNextYear: 159,
  raised: 163.5,
  high: 199.5,
  clients: 34,
  /** Clientes a mais por fração de preço abaixo do mercado. */
  belowSlope: 25,
  /** Acima do mercado: a fração a mais no preço, os clientes e a chance de um mês sem nenhum. */
  curve: [
    [0, 34, 0.02],
    [0.09, 32, 0.03],
    [0.21, 27, 0.06],
    [0.33, 21, 0.11],
  ],
  /** Os preços que a régua mostra. */
  range: [120, 225],
} as const;

/** Os clientes do mês e a chance de um mês sem nenhum, ao preço `price` com o mercado em `reference`. */
export function serviceDemand(price: number, reference: number) {
  const { clients, belowSlope, curve } = SERVICE_PRICE;
  const deviation = price / reference - 1;
  // A conta em ponto flutuante volta aos clientes exatos, e a renda arredonda como a do jogo
  const exact = (value: number) => Math.round(value * 1e6) / 1e6;
  if (deviation <= 0) return { clients: exact(clients - deviation * belowSlope), emptyChance: curve[0][2] };
  let index = 0;
  while (index < curve.length - 2 && deviation > curve[index + 1]![0]) index++;
  const [from, fromClients, fromChance] = curve[index]!;
  const [to, toClients, toChance] = curve[index + 1]!;
  const share = (deviation - from) / (to - from);
  return {
    clients: exact(fromClients + (toClients - fromClients) * share),
    emptyChance: fromChance + (toChance - fromChance) * share,
  };
}

export function servicePriceExample() {
  const { market, marketNextYear, raised, high } = SERVICE_PRICE;
  const revenue = (price: number, reference: number) => price * serviceDemand(price, reference).clients;
  const base = revenue(market, market);
  const up = revenue(raised, market);
  const far = revenue(high, market);
  const later = revenue(market, marketNextYear);
  return {
    base,
    up,
    far,
    later,
    gain: Math.round(up) - Math.round(base),
    loss: Math.round(base) - Math.round(far),
    incomeGrowth: later / base - 1,
    priceGrowth: marketNextYear / market - 1,
  };
}

export const SERVICE_PRICE_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 6 }],
  [6, 1, { until: 12 }],
  [12, 2, { until: 18 }],
  [18, 3, { until: 24 }],
);

export const LOCKED_DOLLAR = {
  salary: 10_000,
  share: 0.6,
  spot: 5,
  cdi: 0.1025,
  fedFunds: 0.05,
  months: 12,
  /** O dólar de cada mês do contrato. */
  path: [4.75, 4.5, 4.5, 4.5, 4.5, 4.75, 5.25, 5.75, 6, 6, 6, 6],
} as const;

/** A parte exportada mês a mês, com e sem a trava de toda ela. */
export function lockedDollarExample() {
  const { salary, share, spot, cdi, fedFunds, months, path } = LOCKED_DOLLAR;
  const exported = salary * share;
  const forward = spot * ((1 + cdi) / (1 + fedFunds)) ** (months / 12);
  const perDollar = exported / spot;
  const locked = perDollar * forward;
  const year = path.map((dollar) => ({ dollar, open: perDollar * dollar, difference: locked - perDollar * dollar }));
  const completed = year.reduce((sum, month) => sum + Math.max(0, month.difference), 0);
  const missed = year.reduce((sum, month) => sum + Math.max(0, -month.difference), 0);
  return { exported, domestic: salary - exported, forward, locked, year, completed, missed, net: completed - missed };
}

export const LOCKED_DOLLAR_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 6 }],
  [6, 1, { until: 12 }],
  [12, 2, { until: 18 }],
  [18, 3, { until: 24 }],
);

export const RENTAL = {
  roomSalary: 9_000,
  incomeFactor: 1.1,
  /** Fração da renda da profissão que vem dos aluguéis. */
  rentShare: 0.2,
  /** As partes de cada imóvel no aluguel: 1 quarto, 2 quartos e casa. */
  weights: [2, 3, 4],
  rentRate: 0.005,
  igpm: 0.08,
  vacancy: 0.05,
  /** Desemprego sobre o neutro e queda do PIB do mês ruim. */
  unemploymentRatio: 1.2,
  gdpFall: 0.01,
  relet: 0.6,
  /** O valor da casa quando o contrato novo sai. */
  houseValueNow: 170_000,
} as const;

export function rentalExample() {
  const { roomSalary, incomeFactor, rentShare, weights, rentRate, igpm } = RENTAL;
  const { vacancy, unemploymentRatio, gdpFall, houseValueNow } = RENTAL;
  const income = roomSalary * incomeFactor;
  const totalRent = income * rentShare;
  const weightSum = weights.reduce((sum, weight) => sum + weight, 0);
  const houses = weights.map((weight) => {
    const rent = (totalRent * weight) / weightSum;
    return { rent, value: rent / rentRate, raised: rent * (1 + igpm) };
  });
  return {
    income,
    salary: income - totalRent,
    totalRent,
    totalValue: houses.reduce((sum, house) => sum + house.value, 0),
    yearlyYield: rentRate * 12,
    houses,
    raisedGain: totalRent * igpm,
    badVacancy: vacancy * unemploymentRatio + gdpFall,
    newRent: houseValueNow * rentRate,
  };
}

export const RENTAL_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 4.5 }],
  [4.5, 1, { until: 8.5 }],
  [8.5, 2, { until: 12.5 }],
  [12.5, 3, { until: 17.5 }],
);

const FIRST_JOB = {
  roomSalary: 4_000,
  startFactor: 0.85,
  finalFactor: 1.3,
  careerYears: 10,
  expenses: 2_400,
  homeDiscount: 0.4,
  homeYears: 3,
  tuitionShare: 0.1,
  specializationYears: 1,
  specializationFactor: 1.6,
  mastersYears: 2,
  mastersStipendShare: 0.35,
  mastersFactor: 2.2,
  doctorateYears: 4,
  doctorateStipendShare: 0.5,
  doctorateFactor: 3,
  // Os dois prazos em que as carreiras são comparadas
  shortHorizon: 15,
  years: 25,
} as const;

/** Um trecho da curva: o salário sobe em linha reta de `start`, no ano `from`, até `end`, no ano `to`. */
interface SalaryStretch {
  from: number;
  start: number;
  to: number;
  end: number;
}

function salaryOn({ from, start, to, end }: SalaryStretch, year: number) {
  return start + ((end - start) * Math.min(year - from, to - from)) / (to - from);
}

/** O degrau concluído no ano `at`: sobe do salário do dia até o múltiplo dele, no fim do trecho antigo mais o degrau. */
function stepStretch(previous: SalaryStretch, at: number, years: number, factor: number): SalaryStretch {
  return {
    from: at,
    start: salaryOn(previous, at),
    to: Math.max(previous.to, at) + years,
    end: FIRST_JOB.roomSalary * factor,
  };
}

/** Os degraus depois da graduação, na ordem em que se sobe: o ano em que cada um conclui e a bolsa de quem a recebe. */
const FIRST_JOB_STEPS = (() => {
  const { homeYears, specializationYears, specializationFactor } = FIRST_JOB;
  const { mastersYears, mastersStipendShare, mastersFactor } = FIRST_JOB;
  const { doctorateYears, doctorateStipendShare, doctorateFactor } = FIRST_JOB;
  const masters = homeYears + mastersYears;
  return [
    { done: homeYears, years: specializationYears, factor: specializationFactor, stipendShare: 0 },
    { done: masters, years: mastersYears, factor: mastersFactor, stipendShare: mastersStipendShare },
    {
      done: masters + doctorateYears,
      years: doctorateYears,
      factor: doctorateFactor,
      stipendShare: doctorateStipendShare,
    },
  ];
})();

/** A curva de salário de cada carreira: a da graduação e a que cada degrau concluído abre. */
const FIRST_JOB_STRETCHES = FIRST_JOB_STEPS.reduce<SalaryStretch[]>(
  (stretches, step) => [...stretches, stepStretch(stretches.at(-1)!, step.done, step.years, step.factor)],
  [
    {
      from: 0,
      start: FIRST_JOB.roomSalary * FIRST_JOB.startFactor,
      to: FIRST_JOB.careerYears,
      end: FIRST_JOB.roomSalary * FIRST_JOB.finalFactor,
    },
  ],
);

/** O que entra no ano `year` de quem sobe os `path` primeiros degraus: o salário ou, no degrau com bolsa, a bolsa. */
function firstJobPay(year: number, path: number) {
  for (const [index, step] of FIRST_JOB_STEPS.slice(0, path).entries()) {
    if (year < step.done) {
      const onStipend = step.stipendShare > 0 && year >= step.done - step.years;
      return onStipend ? FIRST_JOB.roomSalary * step.stipendShare : salaryOn(FIRST_JOB_STRETCHES[index]!, year);
    }
  }
  return salaryOn(FIRST_JOB_STRETCHES[path]!, year);
}

/** A mensalidade do mês: a especialização é o degrau que se paga, feito trabalhando. */
function firstJobTuition(year: number, path: number) {
  const { roomSalary, homeYears, tuitionShare, specializationYears } = FIRST_JOB;
  const enrolled = path > 0 && year >= homeYears - specializationYears && year < homeYears;
  return enrolled ? roomSalary * tuitionShare : 0;
}

/** A despesa do mês, com o desconto da casa dos pais nos primeiros anos. */
function firstJobBill(year: number) {
  const { expenses, homeDiscount, homeYears } = FIRST_JOB;
  return year < homeYears ? expenses * (1 - homeDiscount) : expenses;
}

/** O acumulado de um valor mensal: a posição `m` guarda a soma dos `m` primeiros meses. */
function runningTotal(monthly: (year: number) => number) {
  const totals = [0];
  for (let month = 0; month < FIRST_JOB.years * 12; month++) totals.push(totals[month]! + monthly(month / 12));
  return totals;
}

/**
 * A carreira do Recém-formado: os quatro degraus, a reserva de quem chega ao doutorado mês a mês, tudo o que entrou em
 * cada uma das quatro carreiras mês a mês e o mês em que o degrau com bolsa passa o anterior nessa soma.
 */
export function firstJobExample() {
  const { roomSalary, careerYears, homeYears, shortHorizon, years } = FIRST_JOB;
  const fullBill = firstJobBill(homeYears);
  const rung = (path: number) => {
    const { start: entry, end: final } = FIRST_JOB_STRETCHES[path]!;
    const step = FIRST_JOB_STEPS[path - 1];
    const stipend = roomSalary * (step?.stipendShare ?? 0);
    const shortfall = stipend ? fullBill - stipend : 0;
    const duration = step?.years ?? 0;
    const enrolled = step ? step.done - step.years : 0;
    const done = step?.done ?? 0;
    return {
      entry,
      final,
      enrolled,
      done,
      years: duration,
      stipend,
      shortfall,
      totalShortfall: shortfall * duration * 12,
    };
  };
  const total = (path: number) => runningTotal((year) => firstJobPay(year, path) - firstJobTuition(year, path));
  const ladder = [rung(0), rung(1), rung(2), rung(3)] as const;
  const totals = [total(0), total(1), total(2), total(3)] as const;
  const overtake = (path: 2 | 3) =>
    totals[path].findIndex((sum, month) => month > ladder[path].done * 12 && sum >= totals[path - 1]![month]!);

  return {
    careerYears,
    homeYears,
    shortHorizon,
    years,
    homeBill: firstJobBill(0),
    fullBill,
    tuition: firstJobTuition(homeYears - 1, 1),
    /** O salário de quem fica só com a graduação, no ano pedido. */
    salaryAt: (year: number) => firstJobPay(year, 0),
    ladder,
    saved: runningTotal((year) => firstJobPay(year, 3) - firstJobBill(year) - firstJobTuition(year, 3)),
    totals,
    mastersOvertakes: overtake(2),
    doctorateOvertakes: overtake(3),
  };
}

export const FIRST_JOB_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 9.55 }],
  [9.6, 1, { until: 18.35 }],
  [18.4, 2, { until: 29.95 }],
  [30, 3, { until: 43.35 }],
  [43.4, 4, { until: 56.75 }],
  [56.8, 5, { until: 84 }],
);

export const WELFARE = {
  roomSalary: 4_000,
  gigFactor: 0.5,
  benefitFactor: 0.45,
  expenses: 2_400,
  discount: 0.15,
  depositRate: 0.2,
  depositCap: 0.1,
  /** O que a renda fixa rende no mês, no caso em que o depósito bate no teto. */
  extraYield: 300,
  releaseMonths: 24,
  courseMonths: 12,
  courseGigFactor: 0.5,
  /** O mês do período em que o caixa fica negativo, no exemplo. */
  negativeMonth: 14,
} as const;

export function welfareExample() {
  const { roomSalary, gigFactor, benefitFactor, expenses, discount, depositRate, depositCap } = WELFARE;
  const { releaseMonths, courseMonths, courseGigFactor, extraYield } = WELFARE;
  const gig = roomSalary * gigFactor;
  const benefit = roomSalary * benefitFactor;
  const bill = expenses * (1 - discount);
  // A sobra é o quanto o caixa e a renda fixa cresceram: o rendimento conta nela, e o teto segue a renda
  const deposit = (income: number, yielded = 0) =>
    Math.min((income - bill + yielded) * depositRate, income * depositCap);
  const courseIncome = gig * courseGigFactor + benefit;
  const monthly = deposit(gig + benefit);
  const courseMonthly = deposit(courseIncome);
  return {
    gig,
    benefit,
    income: gig + benefit,
    bill,
    fullBill: expenses,
    left: gig + benefit - bill,
    deposit: monthly,
    yieldLeft: gig + benefit - bill + extraYield,
    yieldShare: (gig + benefit - bill + extraYield) * depositRate,
    depositCeiling: (gig + benefit) * depositCap,
    yieldDeposit: deposit(gig + benefit, extraYield),
    saved: monthly * releaseMonths,
    courseDeposit: courseMonthly,
    courseSaved: courseMonthly * courseMonths,
    salary: roomSalary,
    salaryLeft: roomSalary - expenses,
  };
}

export const WELFARE_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 5 }],
  [5, 1, { until: 14 }],
  [14, 2, { until: 19.5 }],
  [19.5, 3, { until: 26 }],
);

export const PENSION = {
  roomSalary: 4_000,
  incomeFactor: 0.95,
  expenses: 3_000,
  openingMonths: 24,
  converted: 60_000,
  realRate: 0.0813,
  inflation: 0.05,
  redeemed: 20_000,
  /** Alíquota do resgate até 2 anos de plano e depois de 10. */
  earlyTax: 0.35,
  lateTax: 0.1,
  horizons: [0, 5, 10],
} as const;

export function pensionExample() {
  const { roomSalary, incomeFactor, expenses, openingMonths, converted, realRate } = PENSION;
  const { inflation, redeemed, earlyTax, lateTax, horizons } = PENSION;
  const income = roomSalary * incomeFactor;
  const extra = converted * ((1 + realRate) ** (1 / 12) - 1);
  const balance = income * openingMonths;
  return {
    income,
    extra,
    balance,
    balanceLeft: balance - converted,
    years: horizons.map((years) => {
      const factor = (1 + inflation) ** years;
      return { years, income: income * factor, extra: extra * factor, bill: expenses * factor };
    }),
    earlyNet: redeemed * (1 - earlyTax),
    lateNet: redeemed * (1 - lateTax),
  };
}

export const PENSION_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 4 }],
  [4, 1, { until: 8.5 }],
  [8.5, 2, { until: 13 }],
  [13, 3, { until: 18 }],
);

// Trilha Análise: exemplos e linhas do tempo das cenas

/** Retorno sobre o aportado: saldo inicial, aporte mensal, o ganho em cada fim de mês e o mês com profissão. */
export const CONTRIBUTIONS = {
  start: 10_000,
  deposit: 1_000,
  gains: [0, 100, -100, -400, 200, 600, 300, 900, 600, 900, 1_600, 1_500, 2_200],
  salary: 5_000,
  bills: 4_000,
} as const;

/** O ano do exemplo, o mês em que cai mais um aporte e o mês de quem tem profissão. */
export function contributionsExample() {
  const { start, deposit, gains, salary, bills } = CONTRIBUTIONS;
  const months = gains.length - 1;
  const gain = gains[months]!;
  const pocket = start + months * deposit;
  return {
    months,
    gain,
    pocket,
    worth: pocket + gain,
    rate: gain / pocket,
    pocketAfter: pocket + deposit,
    rateAfter: gain / (pocket + deposit),
    saved: salary - bills,
  };
}

/** Ler o backtest: o capital posto na estratégia e o horizonte de cada futuro. */
export const BACKTEST_FUTURES = { capital: 100_000, years: 5 } as const;

/** Quantos de cada 100 futuros do bloco passaram do CDI do mesmo futuro. */
export function beatShare({ net, cdi }: { net: readonly number[]; cdi: readonly number[] }) {
  return Math.round((net.filter((value, i) => value > cdi[i]!).length / net.length) * 100);
}

/**
 * Os 100 futuros do exemplo, ordenados do pior ao melhor valor final (em R$ mil), e o que a tela conta deles.
 * `named` é a posição do futuro da primeira semente.
 */
export function backtestFuturesExample() {
  const ranked = BACKTEST_RUN.net
    .map((value, seed) => ({ value, cdi: BACKTEST_RUN.cdi[seed]!, seed }))
    .sort((a, b) => a.value - b.value);
  const ratios = ranked.map((future) => future.value / future.cdi).sort((a, b) => a - b);
  const half = ranked.length / 2;
  const repeats = [
    [BACKTEST_REPEATS.a20, BACKTEST_REPEATS.b20],
    [BACKTEST_REPEATS.a100, BACKTEST_REPEATS.b100],
  ] as const;
  return {
    ranked,
    named: ranked.findIndex((future) => future.seed === 0),
    wins: ranked.filter((future) => future.value > future.cdi).length,
    medianRatio: (ratios[half - 1]! + ratios[half]!) / 2,
    worst: ranked[0]!.value,
    tenth: ranked[ranked.length / 10 - 1]!.value,
    median: ranked[half - 1]!.value,
    cdiLow: Math.min(...BACKTEST_RUN.cdi),
    cdiHigh: Math.max(...BACKTEST_RUN.cdi),
    repeats,
    referenceRuns: BACKTEST_ALL.runs,
    /** De todos os futuros juntos, quantos em cada 100 passaram do CDI. */
    reference: Math.round((BACKTEST_ALL.wins / BACKTEST_ALL.runs) * 100),
  };
}

/** Giro da carteira: o negociado, o patrimônio médio e as três voltas com uma venda com lucro. */
export const PORTFOLIO_TURNOVER = {
  equity: 100_000,
  traded: 300_000,
  rise: 0.1,
  taxRate: 0.15,
  exemption: 20_000,
  /** Onde cada estilo começa; o último vai até o fim da régua. */
  styles: [
    { name: "Segura", from: 0 },
    { name: "Moderado", from: 0.5 },
    { name: "Ativo", from: 2 },
    { name: "Muito ativo", from: 4 },
  ],
  scaleEnd: 6,
} as const;

/** O mesmo investimento parado e girado (vendido com lucro e recomprado), antes e depois de vender tudo no fim. */
export function portfolioTurnoverExample() {
  const { equity, traded, rise, taxRate } = PORTFOLIO_TURNOVER;
  const sale = equity * (1 + rise);
  const tax = (sale - equity) * taxRate;
  const idle = [equity, sale, sale * (1 + rise)] as const;
  const churned = [equity, sale - tax, (sale - tax) * (1 + rise)] as const;
  return {
    turnover: traded / equity,
    sale,
    profit: sale - equity,
    tax,
    idle,
    churned,
    gap: idle[2] - churned[2],
    idleSold: idle[2] - (idle[2] - equity) * taxRate,
    churnedSold: churned[2] - (churned[2] - churned[1]) * taxRate,
  };
}

/**
 * Custo de impacto: o livro de quem vende uma ação pouco negociada, com o impacto da sala realista
 * (k·√(quantidade ÷ volume médio), que some pela curva (1 − idade/pregões)²).
 */
export const IMPACT_COST = {
  asks: [
    { price: 10.02, size: 700 },
    { price: 10.05, size: 600 },
    { price: 10.08, size: 400 },
    { price: 10.12, size: 400 },
    { price: 10.16, size: 300 },
    { price: 10.2, size: 200 },
  ],
  reference: 10,
  volume: 8_000,
  k: 0.02,
  sessions: 20,
  first: 2_000,
  second: 1_000,
  waits: [1, 5, 10, 20],
} as const;

/** Quanto uma ordem de `quantity` ações empurra o preço do pregão seguinte, em fração. */
export const priceImpact = (quantity: number) => IMPACT_COST.k * Math.sqrt(quantity / IMPACT_COST.volume);

/** O que sobra do empurrão `age` pregões depois de ele aparecer cheio. */
export const impactLeft = (age: number) =>
  age < 0 || age >= IMPACT_COST.sessions ? 0 : (1 - age / IMPACT_COST.sessions) ** 2;

/** Quantas ações uma compra a mercado leva de cada oferta, da mais barata à mais cara. */
function bookFills(quantity: number) {
  let left = quantity;
  return IMPACT_COST.asks.map(({ size }) => {
    const taken = Math.min(size, left);
    left -= taken;
    return taken;
  });
}

const totalCost = (fills: readonly number[], prices: readonly number[]) =>
  fills.reduce((sum, taken, i) => sum + taken * prices[i]!, 0);

/** A compra grande, a segunda compra com e sem o empurrão dela, e o que a segunda paga a mais conforme a espera. */
export function impactCostExample() {
  const { asks, first, second, waits } = IMPACT_COST;
  const prices = asks.map((ask) => ask.price);
  const firstFills = bookFills(first);
  const secondFills = bookFills(second);
  const push = priceImpact(first);
  const pushed = (age: number) => prices.map((price) => cents(price * (1 + push * impactLeft(age))));
  const plain = totalCost(secondFills, prices);
  const next = totalCost(secondFills, pushed(0));
  return {
    prices,
    firstFills,
    secondFills,
    push,
    secondPush: priceImpact(second),
    share: first / IMPACT_COST.volume,
    average: totalCost(firstFills, prices) / first,
    pushed: pushed(0),
    next,
    plain,
    cost: next - plain,
    waits: waits.map((session) => ({ session, cost: Math.round(totalCost(secondFills, pushed(session - 1)) - plain) })),
  };
}

export const RETURN_ON_CONTRIBUTIONS_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 6 }],
  [6, 1, { until: 10.5 }],
  [10.5, 2, { until: 15.5 }],
  [15.5, 3, { until: 20.5 }],
);

export const BACKTEST_FUTURES_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 8 }],
  [8, 1, { until: 14.5 }],
  [14.5, 2, { until: 21 }],
  [21, 3, { until: 42 }],
);

export const PORTFOLIO_TURNOVER_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 5 }],
  [5, 1, { until: 11 }],
  [11, 2, { until: 17 }],
  [17, 3, { until: 22 }],
);

export const TURNOVER_IMPACT_TIMELINE = storyline(
  { until: 0 },
  [0, 0, { until: 5.2 }],
  [5.2, 1, { until: 10.4 }],
  [10.4, 2, { until: 16 }],
  [16, 3, { until: 22 }],
);
