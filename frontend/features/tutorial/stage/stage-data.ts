import type {
  CreditOverview,
  EconomicIndicators,
  FixedIncomeListing,
  FixedIncomeOffer,
  FixedIncomePosition,
  IndicatorSettings,
  MarketQuote,
  Order,
  Position,
  StockCandle,
} from "@/types";
import {
  STAGE_FI_APPLIED,
  STAGE_FI_CDI,
  STAGE_FI_IDS,
  STAGE_FI_PURCHASE_DATE,
  STAGE_FI_RATE,
  stageEffectiveAnnualRate,
  stagePositionValue,
  STAGE_FI_TODAY,
  type FixedIncomeScenario,
} from "./fake-fixed-income";
import {
  STAGE_CREDIT_CASH,
  STAGE_DEBT_LIMIT,
  STAGE_LOAN_RATE,
  STAGE_LOAN_SPREAD,
  STAGE_NETWORTH,
  STAGE_RATING_POINTS,
  STAGE_SELIC,
} from "./fake-loan-quote";
import { STAGE_CASH_CENTS, STAGE_PRICE_CENTS } from "./fake-order-preview";
import { stageLeveragePlan } from "./stage-leverage";

/** Dados fixos dos exemplos: o palco mostra sempre os mesmos números. */

/** Série suave que termina no fechamento, para o mini gráfico de 30 dias da lista. */
const sparklineTo = (close: number, drift: number) =>
  Array.from({ length: 30 }, (_, i) => close * (1 - drift * ((29 - i) / 29) + 0.004 * Math.sin(i * 1.7)));

const quote = (
  id: number,
  ticker: string,
  name: string,
  close: number,
  changePct: number,
  volume: number,
): MarketQuote => ({
  id,
  ticker,
  name,
  asset_class: "STOCK",
  origin: "DOMESTIC",
  open: close * (1 - changePct / 2),
  high: close * 1.012,
  low: close * 0.988,
  close,
  volume,
  price_date: "2023-03-14",
  change: close * changePct,
  change_pct: changePct,
  sparkline: sparklineTo(close, changePct * 3),
  sector: null,
  segment: null,
  state_owned: false,
  fund: false,
});

export const STAGE_QUOTES: MarketQuote[] = [
  quote(1, "PETR4", "Petrobras PN", 38.12, 0.018, 48_200_000),
  quote(2, "VALE3", "Vale ON", 61.4, -0.006, 31_500_000),
  quote(3, "ITUB4", "Itaú Unibanco PN", 27.85, 0.003, 27_900_000),
  quote(4, "BBAS3", "Banco do Brasil ON", 45.02, 0.024, 18_300_000),
  quote(5, "WEGE3", "WEG ON", 36.77, -0.011, 12_100_000),
  quote(6, "ABEV3", "Ambev ON", 13.94, 0.001, 22_800_000),
];

/** A posição de PETR4 logo depois da compra de 100 ações. */
export const STAGE_POSITION: Position = {
  ticker: "PETR4",
  size: "100",
  reserved: "0",
  covering: "0",
  total_cost: "3812.00",
  avg_price: "38.12",
  current_price: "38.12",
  current_value: "3812.00",
  return_value: "0.00",
  return_pct: "0",
  leverage: null,
  lending: null,
};

const sellOrder = (id: string, size: string, price: number): Order => ({
  id,
  player_nickname: "Mercado",
  player_color: null,
  owner: "market",
  action: "sell",
  order_type: "limit",
  status: "pending",
  size,
  remaining: size,
  limit_price: price,
  trigger_price: null,
  trigger_direction: null,
  placed_on: "2023-03-14",
  group_id: null,
  attached_exit: null,
});

/** O livro de quem vende PETR4, da menor venda para a maior. */
export const STAGE_SELL_BOOK: [Order, Order, Order] = [
  sellOrder("s1", "500", 38.12),
  sellOrder("s2", "300", 38.15),
  sellOrder("s3", "800", 38.2),
];

/** A ordem limitada do jogador: compra 100 a R$ 37,50, esperando alguém vender nesse preço. */
export const STAGE_MY_LIMIT_ORDER: Order = {
  id: "m1",
  player_nickname: "Lilo",
  player_color: null,
  owner: "player",
  action: "buy",
  order_type: "limit",
  status: "pending",
  size: "100",
  remaining: "100",
  limit_price: 37.5,
  trigger_price: null,
  trigger_direction: null,
  placed_on: "2023-03-14",
  group_id: null,
  attached_exit: null,
};

/** Pregões do gráfico: os dias úteis dos 30 dias até a data do exemplo. */
const CHART_SESSIONS = 21;
const CHART_LAST_DAY = Date.UTC(2023, 2, 14);

const isoDay = (time: number) => new Date(time).toISOString().slice(0, 10);

/** Os dias úteis que terminam na data do exemplo, do mais antigo ao mais novo. */
const chartDays = () => {
  const days: string[] = [];
  for (let time = CHART_LAST_DAY; days.length < CHART_SESSIONS; time -= 86_400_000) {
    const weekday = new Date(time).getUTCDay();
    if (weekday !== 0 && weekday !== 6) days.unshift(isoDay(time));
  }
  return days;
};

/**
 * Candles do exemplo: o fechamento passa pelos pontos [pregão, preço] e termina na cotação do palco;
 * a oscilação do dia é fixa, para o gráfico sair igual a cada abertura.
 */
function stageCandles(waypoints: readonly (readonly [number, number])[]): StockCandle[] {
  const closeOf = (index: number) => {
    const next = waypoints.findIndex(([at]) => at >= index);
    const [toAt, toPrice] = waypoints[next] ?? waypoints.at(-1)!;
    const [fromAt, fromPrice] = waypoints[Math.max(next - 1, 0)]!;
    const progress = toAt === fromAt ? 1 : (index - fromAt) / (toAt - fromAt);
    const price = fromPrice + (toPrice - fromPrice) * progress;
    return index === CHART_SESSIONS - 1 ? price : price * (1 + 0.008 * Math.sin(index * 2.3));
  };
  return chartDays().map((price_date, index) => {
    const close = closeOf(index);
    const open = index === 0 ? close : closeOf(index - 1);
    return {
      price_date,
      open,
      high: Math.max(open, close) * 1.008,
      low: Math.min(open, close) * 0.992,
      close,
      volume: 30_000_000 + 4_000_000 * Math.sin(index * 1.3),
    };
  });
}

/** PETR4 que caiu a R$ 26,90 e voltou a R$ 38,12: a faixa abaixo da chamada de margem cabe no gráfico. */
export const STAGE_CANDLES_FALLEN = stageCandles([
  [0, 34.2],
  [7, 29.4],
  [11, 26.9],
  [16, 33.5],
  [20, 38.12],
]);

/** PETR4 que subiu a R$ 46,60 e voltou a R$ 38,12: a faixa acima da chamada da venda a descoberto cabe no gráfico. */
export const STAGE_CANDLES_RISEN = stageCandles([
  [0, 41.2],
  [7, 44.6],
  [11, 46.6],
  [16, 42],
  [20, 38.12],
]);

/** O gráfico como abre: só o preço e as linhas da camada "Ordens e posição". */
export const STAGE_CHART_SETTINGS: IndicatorSettings = {
  visible: [],
  params: {
    averages: [],
    bollinger_period: 20,
    bollinger_deviations: 2,
    rsi_period: 14,
    rsi_overbought: 70,
    rsi_oversold: 30,
    macd_fast: 12,
    macd_slow: 26,
    macd_signal: 9,
    stochastic_k: 14,
    stochastic_d: 3,
    atr_period: 14,
  },
  patterns: false,
  pattern_strength: "medium",
  indecision_patterns: false,
  orders: true,
};

/** A posição de 100 PETR4 aberta com margem ou a descoberto a R$ 38,12, com a chamada de margem do motor. */
export function stageLeveragedPosition(side: "margin" | "short"): Position {
  const plan = stageLeveragePlan({ side, quantity: 100, priceCents: STAGE_PRICE_CENTS, cashCents: STAGE_CASH_CENTS });
  const sign = side === "margin" ? 1 : -1;
  return {
    ...STAGE_POSITION,
    size: String(sign * 100),
    total_cost: (sign * 3812).toFixed(2),
    current_value: (sign * 3812).toFixed(2),
    leverage: {
      side,
      collateral: side === "margin" ? "0.00" : plan.preview.own_cash,
      fi_block: "0.00",
      loan: plan.preview.loan,
      share: "0.5",
      charges_paid: "0.00",
      price_result: "0.00",
      dividends_paid: "0.00",
      close_cash: plan.preview.own_cash,
      close_fixed_income: "0.00",
      call_price: plan.preview.call_price,
      called: false,
      deadline: null,
    },
  };
}

/** O crédito do exemplo: nota A, nenhuma dívida e a carteira rendendo acima do juro da oferta. */
export const STAGE_CREDIT_OVERVIEW: CreditOverview = {
  debt: "0.00",
  loan_debt: "0.00",
  fee_payable: "0.00",
  open_loans: 0,
  closed_loans: 0,
  networth: STAGE_NETWORTH.toFixed(2),
  assets: STAGE_NETWORTH.toFixed(2),
  cash: STAGE_CREDIT_CASH.toFixed(2),
  leverage: "0",
  next_installments_month: null,
  next_installments_total: "0.00",
  next_installments_first: null,
  next_installments_last: null,
  cash_covers_next: true,
  rating: {
    grade: "A",
    points: STAGE_RATING_POINTS,
    previous_grade: null,
    previous_points: null,
    next_review: "2023-03-31",
    leverage: { points: "40", max_points: "40", value: "0" },
    volatility: { points: "6", max_points: "30", value: "0.36" },
    payments: { points: "30", max_points: "30", late_installments: 0 },
    ladder: [],
  },
  offer: {
    available: true,
    selic: String(STAGE_SELIC),
    spread: String(STAGE_LOAN_SPREAD),
    annual_rate: String(STAGE_LOAN_RATE),
    best_fixed_income_rate: null,
    max_amount: (STAGE_NETWORTH * STAGE_DEBT_LIMIT).toFixed(2),
    debt_limit: String(STAGE_DEBT_LIMIT),
    debt_limit_amount: (STAGE_NETWORTH * STAGE_DEBT_LIMIT).toFixed(2),
  },
  loans: [],
  payroll_loans: [],
  upcoming: [],
  history: [],
  suggestions: [],
  portfolio_return_12m: "0.182",
};

/** Os indicadores do exemplo: o CDI de 10% que a renda fixa usa, e a SELIC no mesmo valor. */
export const STAGE_INDICATORS: EconomicIndicators = {
  ipca: "0.05",
  selic: String(STAGE_SELIC),
  cdi: String(STAGE_FI_CDI),
  fed: "0.05",
};

const offerOf = (
  fields: Pick<FixedIncomeOffer, "asset_uuid" | "name" | "issuer" | "investment_type" | "maturity_date"> &
    Partial<FixedIncomeListing> & { pct: number },
): FixedIncomeListing => {
  const { pct, ...rest } = fields;
  return {
    rate_index: "CDI",
    interest_rate: String(pct),
    daily_liquidity: false,
    player_cap: null,
    offered_until: null,
    risk_premium: null,
    index_rate: String(STAGE_FI_CDI),
    effective_annual_rate: String(stageEffectiveAnnualRate(pct)),
    tax_exempt: false,
    income_tax_rate_at_start: "0.225",
    income_tax_rate_at_maturity: "0.15",
    fx_rate: null,
    fx_iof_rate: null,
    profession_offer: false,
    bank_id: null,
    available: null,
    in_catalog: true,
    fgc_covered: true,
    credit_grade: null,
    ticker: null,
    min_amount: null,
    defaulted_on: null,
    held_value: null,
    ...rest,
  };
};

/** O CDB de 100% do CDI, aberto a partida inteira: a linha fixada no topo da lista e o título do exemplo. */
export const STAGE_FI_PERMANENT_OFFER = offerOf({
  asset_uuid: STAGE_FI_IDS.invest,
  name: "CDB Nubank Liquidez Diária",
  issuer: "Nubank",
  investment_type: "CDB",
  maturity_date: "2050-03-14",
  daily_liquidity: true,
  pct: STAGE_FI_RATE,
});

/** A oferta rara do mês: 110% do CDI, liquidez diária e teto de R$ 20 mil por jogador. */
export const STAGE_FI_RARE_OFFER = offerOf({
  asset_uuid: "stage-cdb-rare",
  name: "CDB Banco Inter Liquidez Diária",
  issuer: "Banco Inter",
  investment_type: "CDB",
  maturity_date: "2025-03-14",
  daily_liquidity: true,
  player_cap: "20000",
  offered_until: "2023-03-31",
  pct: 1.1,
});

/** Ofertas do mês sem liquidez diária, para a comparação de taxa e prazo na lista. */
export const STAGE_FI_LOCKED_OFFERS: FixedIncomeListing[] = [
  offerOf({
    asset_uuid: "stage-cdb-locked",
    name: "CDB XP",
    issuer: "XP",
    investment_type: "CDB",
    maturity_date: "2026-03-14",
    pct: 1.04,
  }),
  offerOf({
    asset_uuid: "stage-lci-locked",
    name: "LCI Santander",
    issuer: "Santander",
    investment_type: "LCI",
    maturity_date: "2025-03-14",
    tax_exempt: true,
    income_tax_rate_at_start: "0",
    income_tax_rate_at_maturity: "0",
    pct: 0.92,
  }),
];

/** A aplicação de R$ 5.000 no título do exemplo, com o valor que ele tem no dia de cada resgate. */
export function stageFixedIncomePosition(scenario: Exclude<FixedIncomeScenario, "invest">): FixedIncomePosition {
  const value = stagePositionValue(STAGE_FI_TODAY[scenario]);
  const offer = STAGE_FI_PERMANENT_OFFER;
  return {
    asset: {
      asset_uuid: STAGE_FI_IDS[scenario],
      name: offer.name,
      issuer: offer.issuer,
      investment_type: offer.investment_type,
      rate_index: offer.rate_index,
      maturity_date: offer.maturity_date,
      interest_rate: offer.interest_rate,
      daily_liquidity: offer.daily_liquidity,
      player_cap: offer.player_cap,
      offered_until: offer.offered_until,
      risk_premium: offer.risk_premium,
    },
    total_applied: STAGE_FI_APPLIED.toFixed(2),
    current_value: value.toFixed(2),
    market_value: value.toFixed(2),
    mark: "0.00",
    first_applied_date: STAGE_FI_PURCHASE_DATE,
    return_value: (value - STAGE_FI_APPLIED).toFixed(2),
    return_pct: String((value - STAGE_FI_APPLIED) / STAGE_FI_APPLIED),
    portfolio_pct: "0.1",
    redeemable_today: value.toFixed(2),
    usd_amount: null,
    fx_rate: null,
  };
}
