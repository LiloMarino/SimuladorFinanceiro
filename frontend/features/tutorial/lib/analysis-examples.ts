/**
 * Os números dos tópicos de análise da carteira: os dois retornos, Sharpe e Sortino, o giro, a nota da partida e a
 * origem do resultado. As cenas e os testes leem as mesmas contas.
 */

/** Pregões de um ano. */
export const YEAR_SESSIONS = 252;
const CDI_YEAR = 0.1;
const CDI_DAY = Math.log(1 + CDI_YEAR) / YEAR_SESSIONS;

const sum = (values: readonly number[]) => values.reduce((total, value) => total + value, 0);
const mean = (values: readonly number[]) => sum(values) / values.length;
const fraction = (value: number) => value - Math.floor(value);

/** Ruído com semente: o mesmo traçado em toda abertura da cena. */
const noise = (length: number, seed: number) =>
  Array.from({ length }, (_, i) => {
    const u = fraction(Math.sin((i + 1) * 12.9898 + seed * 78.233) * 43758.5453);
    const v = fraction(Math.sin((i + 1) * 39.3467 + seed * 11.135) * 24634.6345);
    return Math.sqrt(-2 * Math.log(Math.max(u, 1e-6))) * Math.cos(2 * Math.PI * v);
  });

/** A série com média 0 e desvio 1. */
const standardized = (values: readonly number[]) => {
  const middle = mean(values);
  const deviation = Math.sqrt(sum(values.map((value) => (value - middle) ** 2)) / (values.length - 1));
  return values.map((value) => (value - middle) / deviation);
};

/** Retornos diários em log que fecham em `total`, com a volatilidade anual `volatility` e a assimetria `skew`. */
const walk = (seed: number, total: number, volatility: number, skew = 0, sessions = YEAR_SESSIONS) =>
  standardized(standardized(noise(sessions, seed)).map((x) => x + skew * (x * x - 1))).map(
    (x) => (x * volatility) / Math.sqrt(YEAR_SESSIONS) + Math.log(1 + total) / sessions,
  );

/** A linha que começa em 1 e acumula os retornos em log. */
const cumulate = (logs: readonly number[]) => {
  let total = 0;
  return [1, ...logs.map((log) => Math.exp((total += log)))];
};

/** Duas pessoas, as mesmas ações: uma põe tudo no começo e a outra deixa quase tudo para o fim da alta. */
export const PORTFOLIO_RETURNS = {
  pocket: 20_000,
  first: 2_000,
  contributionSession: 221,
  riseAtContribution: 0.18,
  yearRise: 0.2,
  quarterRise: 0.02,
  cdi: CDI_YEAR,
} as const;

export function portfolioReturnsExample() {
  const { pocket, first, contributionSession, riseAtContribution, yearRise, quarterRise } = PORTFOLIO_RETURNS;
  const second = pocket - first;
  // A cota chega ao dia do aporte com a primeira alta e fecha o ano com a alta toda
  const rest = cumulate(
    walk(3, (1 + yearRise) / (1 + riseAtContribution) - 1, 0.07, 0, YEAR_SESSIONS - contributionSession),
  );
  const share = [
    ...cumulate(walk(7, riseAtContribution, 0.09, 0, contributionSession)),
    ...rest.slice(1).map((value) => value * (1 + riseAtContribution)),
  ];
  const bought = second / share[contributionSession]!;
  const ana = share.map((price) => pocket * price);
  const beto = share.map((price, session) => (session < contributionSession ? first : first + bought) * price);
  return {
    share,
    second,
    bought,
    ana,
    beto,
    anaGain: ana.at(-1)! / pocket - 1,
    betoGain: beto.at(-1)! / pocket - 1,
    accumulated: share.at(-1)! - 1,
    /** A cota no fim de cada trimestre, repetindo o primeiro. */
    quarters: Array.from({ length: 5 }, (_, quarter) => (1 + quarterRise) ** quarter),
    annual: (1 + quarterRise) ** 4 - 1,
  };
}

/** Duas carteiras que renderam igual, uma balançando o dobro da outra. */
export const SHARPE_SORTINO = { total: 0.18, cdi: CDI_YEAR, wild: 0.16, calm: 0.08 } as const;

export function sharpeSortinoExample() {
  const { total, cdi, wild, calm } = SHARPE_SORTINO;
  const gain = total - cdi;
  const measure = (logs: readonly number[]) => {
    const middle = mean(logs);
    const volatility = Math.sqrt((sum(logs.map((log) => (log - middle) ** 2)) / (YEAR_SESSIONS - 1)) * YEAR_SESSIONS);
    // O balanço das quedas só conta os pregões que renderam menos que o CDI
    const downside = Math.sqrt(
      (sum(logs.map((log) => Math.min(log - CDI_DAY, 0) ** 2)) / YEAR_SESSIONS) * YEAR_SESSIONS,
    );
    return { logs, line: cumulate(logs), volatility, downside, sharpe: gain / volatility, sortino: gain / downside };
  };
  return {
    gain,
    wild: measure(walk(2, total, wild, 0.1172)),
    calm: measure(walk(88, total, calm)),
    cdiLine: Array.from({ length: YEAR_SESSIONS + 1 }, (_, session) => Math.exp(CDI_DAY * session)),
  };
}

/** A carteira que vende com lucro e recompra, e a troca da mesma ação esperando uma queda. */
export const PORTFOLIO_TURNOVER = {
  shares: 1_000,
  buy: 100,
  sell: 110,
  fall: 99,
  rise: 115,
  /** Quanto a ação sobe depois da troca sem motivo. */
  laterRise: 0.1,
  taxRate: 0.15,
  /** Quanto a carteira valeu, em média, no período. */
  average: 106_166,
  /** Onde cada estilo começa; o último vai até o fim da régua. */
  styles: [
    { name: "Segura", from: 0 },
    { name: "Moderado", from: 0.5 },
    { name: "Ativo", from: 2 },
    { name: "Muito ativo", from: 4 },
  ],
  scaleEnd: 6,
  /** Os preços desenhados: até a venda, os dois futuros dela e a outra ação comprada com o dinheiro. */
  prices: {
    toSale: [100, 101.4, 100.6, 102.8, 104.1, 103.2, 105.4, 104.7, 106.9, 108.4, 107.5, 109.1, 110],
    falling: [110, 109, 109.6, 107.2, 105.8, 106.4, 103.9, 102.2, 102.9, 100.6, 99.8, 100.3, 99],
    rising: [110, 109.2, 110.8, 110.1, 111.9, 111.3, 112.8, 112.1, 113.6, 113, 114.4, 113.9, 115],
    other: [50, 49.4, 50.3, 51, 50.2, 51.4, 50.7, 51.8, 51.1, 52.3, 51.6, 52.6, 53],
  },
} as const;

export function portfolioTurnoverExample() {
  const { shares, buy, sell, fall, rise, laterRise, taxRate, average, styles } = PORTFOLIO_TURNOVER;
  const cost = shares * buy;
  const sale = shares * sell;
  const tax = (sale - cost) * taxRate;
  const left = sale - tax;
  const traded = cost + sale + left;
  const turnover = traded / average;
  // Vender tudo depois de a ação subir mais, sem ter mexido e tendo trocado na hora
  const sellLater = (value: number, bought: number, paid: number) => {
    const after = value * (1 + laterRise);
    const due = (after - bought) * taxRate;
    return { before: value, after, paid, due, net: after - due };
  };
  const idle = sellLater(sale, cost, 0);
  const churned = sellLater(left, left, tax);
  return {
    cost,
    sale,
    profit: sale - cost,
    tax,
    left,
    traded,
    turnover,
    style: styles.filter((range) => turnover >= range.from).length - 1,
    /** Quantas ações o dinheiro da venda recompra em cada futuro, só as inteiras. */
    afterFall: Math.floor(left / fall),
    afterRise: Math.floor(left / rise),
    breakeven: left / shares,
    breakevenDrop: 1 - left / shares / sell,
    idle,
    churned,
    gap: idle.net - churned.net,
  };
}

/** A partida de um ano do exemplo: o retorno de cada mês, e o mesmo ano com uma queda funda no meio. */
export const MATCH_SCORE = {
  months: [0.013, -0.012, 0.053, 0.033, 0.004, 0.066, -0.108, 0.053, 0.064, 0.018, 0.059, 0.005],
  crash: { month: 6, value: -0.3, recovery: [7, 8, 10] },
  cdi: CDI_YEAR,
  ibovespa: 0.075,
} as const;

const MONTH_SESSIONS = YEAR_SESSIONS / 12;

/** Os pregões da partida, que fecham cada mês no retorno dele. */
const matchLogs = (months: readonly number[]) => {
  const shocks = noise(YEAR_SESSIONS, 2530);
  return Array.from({ length: 12 }, (_, month) => {
    const chunk = shocks.slice(month * MONTH_SESSIONS, (month + 1) * MONTH_SESSIONS);
    const middle = mean(chunk);
    return chunk.map((shock) => (shock - middle) * 0.0125 + Math.log(1 + months[month]!) / MONTH_SESSIONS);
  }).flat();
};

/** Os pontos de uma medida: 0 em `zero`, 100 em `full` e sem teto. */
const points = (value: number, zero: number, full: number) => Math.max(0, (100 * (value - zero)) / (full - zero));

/** A nota de uma partida, com as faixas de cada medida iguais às do relatório. */
function readMatch(months: readonly number[]) {
  const logs = matchLogs(months);
  const line = cumulate(logs);
  const total = line.at(-1)! - 1;
  const middle = mean(logs);
  const volatility = Math.sqrt((sum(logs.map((log) => (log - middle) ** 2)) / (YEAR_SESSIONS - 1)) * YEAR_SESSIONS);
  const excess = logs.map((log) => log - CDI_DAY);
  const extra = mean(excess) * YEAR_SESSIONS;
  const downside = Math.sqrt((sum(excess.map((x) => Math.min(x, 0) ** 2)) / YEAR_SESSIONS) * YEAR_SESSIONS);

  // A maior queda (do topo ao fundo) e o maior tempo abaixo de um topo, com o pregão em que ele acaba
  let peak = 0;
  let below = 0;
  let drawdown = 0;
  let top = 0;
  let low = 0;
  let under = 0;
  let back = 0;
  line.forEach((value, session) => {
    if (value >= line[peak]!) {
      peak = session;
      below = 0;
    } else below += 1;
    const fall = 1 - value / line[peak]!;
    if (fall > drawdown) {
      drawdown = fall;
      top = peak;
      low = session;
    }
    if (below > under) {
      under = below;
      back = session + 1;
    }
  });

  const cdiMonth = (1 + CDI_YEAR) ** (1 / 12) - 1;
  const calendar = months.map((value) => ({ positive: value > 0, aboveCdi: value > cdiMonth }));
  const above = calendar.filter((month) => month.aboveCdi).length;
  const positive = calendar.filter((month) => month.positive).length;
  const sharpe = extra / volatility;
  const sortino = extra / downside;
  // Retorno, risco, consistência e eficiência
  const axes = [
    mean([points(total - CDI_YEAR, -0.1, 0.1), points(total - MATCH_SCORE.ibovespa, -0.15, 0.15)]),
    mean([
      points(drawdown, 0.5, 0),
      points(volatility, 0.4, 0),
      points(under, YEAR_SESSIONS, 0),
      points(Math.min(...months), -0.2, 0),
    ]),
    mean([points(above, 0, 12), points(positive, 0, 12)]),
    mean([points(sharpe, -1, 2), points(sortino, -1, 3)]),
  ];

  return {
    line,
    total,
    volatility,
    drawdown,
    top,
    low,
    under,
    back,
    calendar,
    above,
    positive,
    sharpe,
    sortino,
    axes,
    score: sum(axes),
  };
}

export function matchScoreExample() {
  const { months, crash } = MATCH_SCORE;
  // A queda do meio afunda, e os meses seguintes compensam: o ano fecha no mesmo lugar
  const recovery = ((1 + months[crash.month]) / (1 + crash.value)) ** (1 / crash.recovery.length);
  const crashed = months.map((value, month) => {
    if (month === crash.month) return crash.value;
    return (crash.recovery as readonly number[]).includes(month) ? (1 + value) * recovery - 1 : value;
  });
  // O que o mesmo dinheiro teria feito no CDI e no Ibovespa, pregão a pregão
  const yearLine = (rate: number) =>
    Array.from({ length: YEAR_SESSIONS + 1 }, (_, session) => (1 + rate) ** (session / YEAR_SESSIONS));
  return {
    match: readMatch(months),
    crashed: readMatch(crashed),
    cdiLine: yearLine(MATCH_SCORE.cdi),
    ibovespaLine: yearLine(MATCH_SCORE.ibovespa),
  };
}

/** O resultado de um ano separado pela origem, na ordem do relatório. */
export const RETURN_SOURCES = {
  contributed: 100_000,
  income: 2_340,
  fixedIncome: 3_100,
  appreciation: 8_500,
  costs: -1_460,
} as const;

export function returnSourcesExample() {
  const { contributed, income, fixedIncome, appreciation, costs } = RETURN_SOURCES;
  const result = income + fixedIncome + appreciation + costs;
  return {
    final: contributed + result,
    result,
    rate: result / contributed,
    /** A fatia dos proventos no resultado e quantos pontos do retorno são deles. */
    incomeShare: income / result,
    incomeRate: income / contributed,
  };
}
