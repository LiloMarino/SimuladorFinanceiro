import type { FixedIncomeQuote, FixedIncomeRedemptionQuote } from "@/types";
import { STAGE_SELIC } from "./fake-loan-quote";

/**
 * Dados do exemplo de renda fixa: um CDB de 110% do CDI com liquidez diária, R$ 5.000 aplicados numa terça de
 * março de 2023, com o CDI em 10% ao ano (o CDI acompanha a SELIC do palco).
 */
export const STAGE_FI_CDI = STAGE_SELIC;
export const STAGE_FI_RATE = 1.1;
export const STAGE_FI_APPLIED = 5000;
export const STAGE_FI_PURCHASE_DATE = "2023-03-14";
/** O caixa do jogador antes de aplicar; depois da aplicação sobram R$ 25.000. */
const STAGE_FI_CASH = 30_000;
/** O teto por jogador da oferta rara. */
export const STAGE_FI_CAP = 20_000;
/** Quando o catálogo da oferta rara vira. */
export const STAGE_FI_OFFERED_UNTIL = "2023-03-31";

/** Os três momentos do exemplo: a aplicação, o resgate dez dias depois e o resgate um ano depois. */
export type FixedIncomeScenario = "invest" | "early" | "late";

/**
 * Cada momento tem o seu próprio id de título: é por ele que a rede do palco sabe a data em que a boleta está,
 * já que o pedido leva só o id e o valor.
 */
export const STAGE_FI_IDS: Record<FixedIncomeScenario, string> = {
  invest: "stage-cdb-invest",
  early: "stage-cdb-early",
  late: "stage-cdb-late",
};

/** A data de hoje da boleta em cada momento. */
export const STAGE_FI_TODAY: Record<FixedIncomeScenario, string> = {
  invest: STAGE_FI_PURCHASE_DATE,
  early: "2023-03-24",
  late: "2024-03-14",
};

/** O momento a que o id de título do palco pertence; nulo para qualquer outro id. */
export function scenarioOfAssetId(assetId: string): FixedIncomeScenario | null {
  const found = (Object.keys(STAGE_FI_IDS) as FixedIncomeScenario[]).find((key) => STAGE_FI_IDS[key] === assetId);
  return found ?? null;
}

const BUSINESS_DAYS_PER_YEAR = 252;
const DAY_MS = 86_400_000;
/** IOF dos dias corridos 1 a 29: sobre o rendimento, zerando do 30º dia em diante. */
const IOF_TABLE = [
  96, 93, 90, 86, 83, 80, 76, 73, 70, 66, 63, 60, 56, 53, 50, 46, 43, 40, 36, 33, 30, 26, 23, 20, 16, 13, 10, 6, 3,
];
const IOF_FREE_DAYS = IOF_TABLE.length + 1;
/** O IR pelos dias corridos de aplicação: até o limite de cada faixa, e depois dela a alíquota final. */
const IR_BRACKETS: readonly (readonly [number, number])[] = [
  [180, 0.225],
  [360, 0.2],
  [720, 0.175],
];
const IR_FLOOR = 0.15;
const EPSILON = 1e-7;

/** Arredonda para centavos com o meio para o par, como o servidor. */
function roundCents(value: number): number {
  const scaled = value * 100;
  const floor = Math.floor(scaled);
  const diff = scaled - floor;
  const cents = Math.abs(diff - 0.5) < EPSILON ? (floor % 2 === 0 ? floor : floor + 1) : Math.round(scaled);
  return cents / 100;
}

const money = (value: number) => value.toFixed(2);

const timeOf = (iso: string) => {
  const [year, month, day] = iso.split("-").map(Number) as [number, number, number];
  return Date.UTC(year, month - 1, day);
};

const isoOf = (time: number) => new Date(time).toISOString().slice(0, 10);

const addDays = (iso: string, days: number) => isoOf(timeOf(iso) + days * DAY_MS);

/** Os dias úteis (segunda a sexta) depois da compra, até o dia dado inclusive: são os dias em que o título rende. */
function businessDaysBetween(from: string, to: string): number {
  let count = 0;
  for (let time = timeOf(from) + DAY_MS; time <= timeOf(to); time += DAY_MS) {
    const weekday = new Date(time).getUTCDay();
    if (weekday !== 0 && weekday !== 6) count++;
  }
  return count;
}

const daysBetween = (from: string, to: string) => Math.round((timeOf(to) - timeOf(from)) / DAY_MS);

const iofRateAt = (daysHeld: number) => (daysHeld >= IOF_FREE_DAYS ? 0 : IOF_TABLE[Math.max(daysHeld, 1) - 1]! / 100);

const incomeTaxRateAt = (daysHeld: number) => IR_BRACKETS.find(([maxDays]) => daysHeld <= maxDays)?.[1] ?? IR_FLOOR;

/** O fator de um dia útil de um título que paga `pct` do CDI (1,1 é 110%). */
const dailyFactor = (pct: number) => 1 + ((1 + STAGE_FI_CDI) ** (1 / BUSINESS_DAYS_PER_YEAR) - 1) * pct;

/** A taxa de um ano inteiro de um título que paga `pct` do CDI: é o "Equivale hoje" da lista. */
export const stageEffectiveAnnualRate = (pct: number) => dailyFactor(pct) ** BUSINESS_DAYS_PER_YEAR - 1;

const DAILY_FACTOR = dailyFactor(STAGE_FI_RATE);

/** O que o título vale em reais numa data, depois dos dias úteis de rendimento; sem arredondar. */
export function stagePositionValue(today: string): number {
  return STAGE_FI_APPLIED * DAILY_FACTOR ** businessDaysBetween(STAGE_FI_PURCHASE_DATE, today);
}

/** A cotação da aba "Investir": o caixa antes e depois, o teto da oferta e as faixas do IR. */
export function fakeProjection(amount: number): FixedIncomeQuote {
  return {
    amount: money(amount),
    index_rate: String(STAGE_FI_CDI),
    business_days: 0,
    redemption_date: STAGE_FI_PURCHASE_DATE,
    income_tax_rate: String(IR_BRACKETS[0]![1]),
    effective_annual_rate: String(stageEffectiveAnnualRate(STAGE_FI_RATE)),
    gross_amount: null,
    gross_return: null,
    gross_return_pct: null,
    income_tax: null,
    income_tax_pct: null,
    net_amount: null,
    net_return: null,
    net_return_pct: null,
    cash_before: money(STAGE_FI_CASH),
    cash_after: money(STAGE_FI_CASH - amount),
    max_amount: money(Math.min(STAGE_FI_CASH, STAGE_FI_CAP)),
    cap_used: "0.00",
    income_tax_brackets: [
      ...IR_BRACKETS.map(([maxDays, rate]) => ({ max_days: maxDays, rate: String(rate) })),
      { max_days: null, rate: String(IR_FLOOR) },
    ],
  };
}

/** A queda do IR que vem depois da data de hoje, ou nada quando ele já está na alíquota final. */
function nextTaxDrop(daysHeld: number): FixedIncomeRedemptionQuote["next_tax_drop"] {
  const bracketIndex = IR_BRACKETS.findIndex(([maxDays]) => daysHeld <= maxDays);
  if (bracketIndex === -1) return null;
  const [maxDays] = IR_BRACKETS[bracketIndex]!;
  const nextRate = IR_BRACKETS[bracketIndex + 1]?.[1] ?? IR_FLOOR;
  return { on: addDays(STAGE_FI_PURCHASE_DATE, maxDays + 1), rate: String(nextRate) };
}

/**
 * A cotação do resgate no mesmo cálculo do servidor: o IOF incide no rendimento, o IR no que sobra, e o
 * valor pedido é o que cai no caixa. Pedir o máximo resgata o título inteiro.
 */
export function fakeRedemptionQuote(scenario: "early" | "late", amount: number): FixedIncomeRedemptionQuote {
  return redemptionQuoteOn(STAGE_FI_TODAY[scenario], amount);
}

/** A mesma cotação do resgate para qualquer data de hoje (ISO) depois da compra. */
function redemptionQuoteOn(today: string, amount: number): FixedIncomeRedemptionQuote {
  const value = stagePositionValue(today);
  const daysHeld = daysBetween(STAGE_FI_PURCHASE_DATE, today);
  const iofRate = iofRateAt(daysHeld);
  const irRate = incomeTaxRateAt(daysHeld);
  const profitShare = Math.max(value - STAGE_FI_APPLIED, 0) / value;

  // O título inteiro: IOF sobre o rendimento, IR sobre o que sobra do rendimento
  const fullGross = roundCents(value);
  const fullYield = roundCents(fullGross * profitShare);
  const fullIof = roundCents(fullYield * iofRate);
  const fullIr = roundCents((fullYield - fullIof) * irRate);
  const maxAmount = roundCents(fullGross - fullIof - fullIr);

  const base = {
    amount: money(amount),
    max_amount: money(maxAmount),
    position_value: money(fullGross),
    total_applied: money(STAGE_FI_APPLIED),
    first_applied_date: STAGE_FI_PURCHASE_DATE,
    days_held: daysHeld,
    iof_rate: String(iofRate),
    income_tax_rate: String(irRate),
    cash_before: money(STAGE_FI_CASH - STAGE_FI_APPLIED),
    next_tax_drop: nextTaxDrop(daysHeld),
    iof_free_date: daysHeld < IOF_FREE_DAYS ? addDays(STAGE_FI_PURCHASE_DATE, IOF_FREE_DAYS) : null,
  };
  const unpriced = {
    gross_amount: null,
    yield_amount: null,
    iof: null,
    income_tax: null,
    net_amount: null,
    cash_after: null,
    remaining: null,
    full: false,
  };

  if (amount <= 0 || amount > maxAmount) return { ...base, ...unpriced };

  const cashBefore = STAGE_FI_CASH - STAGE_FI_APPLIED;
  if (amount >= maxAmount) {
    return {
      ...base,
      gross_amount: money(fullGross),
      yield_amount: money(fullYield),
      iof: money(fullIof),
      income_tax: money(fullIr),
      net_amount: money(maxAmount),
      cash_after: money(cashBefore + maxAmount),
      remaining: "0.00",
      full: true,
    };
  }

  // Parte do título: o bruto é o líquido pedido mais os impostos que incidem sobre essa parte
  const taxShare = profitShare * (iofRate + irRate - irRate * iofRate);
  const rawGross = amount / (1 - taxShare);
  const partYield = rawGross * profitShare;
  const iof = roundCents(partYield * iofRate);
  const incomeTax = roundCents((partYield - iof) * irRate);
  const gross = roundCents(amount + iof + incomeTax);
  return {
    ...base,
    gross_amount: money(gross),
    yield_amount: money(roundCents(gross * profitShare)),
    iof: money(iof),
    income_tax: money(incomeTax),
    net_amount: money(amount),
    cash_after: money(cashBefore + amount),
    remaining: money(roundCents(value - gross)),
    full: false,
  };
}

/** A data (ISO) que cai `days` dias corridos depois da compra. */
export const stageDateAt = (days: number) => addDays(STAGE_FI_PURCHASE_DATE, days);

/** O que o título vale em reais `days` dias corridos depois da compra; sem arredondar. */
export const stageValueAt = (days: number) => stagePositionValue(stageDateAt(days));

/** O dia em que o título rende: segunda a sexta. */
export function stageIsBusinessDay(days: number): boolean {
  const weekday = new Date(timeOf(stageDateAt(days))).getUTCDay();
  return weekday !== 0 && weekday !== 6;
}

/** Quantos dias úteis o título já rendeu `days` dias corridos depois da compra. */
export const stageBusinessDays = (days: number) => businessDaysBetween(STAGE_FI_PURCHASE_DATE, stageDateAt(days));

/** O resgate de tudo `days` dias corridos depois da compra, em números: o que o relógio do título mostra. */
export function stageClockAt(days: number) {
  const date = stageDateAt(days);
  const max = Number(redemptionQuoteOn(date, 0).max_amount);
  const quote = redemptionQuoteOn(date, max);
  const yieldAmount = Number(quote.yield_amount);
  const iof = Number(quote.iof);
  const incomeTax = Number(quote.income_tax);
  return {
    days,
    date,
    gross: Number(quote.gross_amount),
    yieldAmount,
    iof,
    incomeTax,
    kept: roundCents(yieldAmount - iof - incomeTax),
    net: Number(quote.net_amount),
    iofRate: Number(quote.iof_rate),
    incomeTaxRate: Number(quote.income_tax_rate),
  };
}

/** Os meses do ano de aplicação: do mês da compra ao mesmo mês do ano seguinte, com os dias corridos em que cada um acaba. */
export const STAGE_FI_MONTHS = (() => {
  const [startYear, startMonth] = STAGE_FI_PURCHASE_DATE.split("-").map(Number) as [number, number];
  const totalDays = daysBetween(STAGE_FI_PURCHASE_DATE, STAGE_FI_TODAY.late);
  return Array.from({ length: 13 }, (_, index) => {
    const monthIndex = startMonth - 1 + index;
    const year = startYear + Math.floor(monthIndex / 12);
    const month = monthIndex % 12;
    const lastDay = Date.UTC(year, month + 1, 0);
    const from = index === 0 ? 0 : daysBetween(STAGE_FI_PURCHASE_DATE, isoOf(Date.UTC(year, month, 0)));
    const to = index === 12 ? totalDays : daysBetween(STAGE_FI_PURCHASE_DATE, isoOf(lastDay));
    return { year, month, from, to };
  });
})();
