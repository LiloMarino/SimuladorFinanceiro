/**
 * Os números dos tópicos de ágio, taxa de administração, rendimento e fusão de gestoras. As cenas e os testes leem as
 * mesmas contas.
 */

import { clamp, lerp } from "../figure/scene-math";

const sum = (values: readonly number[]) => values.reduce((total, value) => total + value, 0);

/** A lista dos acumulados, a partir do zero. */
const running = (values: readonly number[]) =>
  values.reduce<number[]>((totals, value) => [...totals, totals.at(-1)! + value], [0]);

// Ágio e P/VP

type Anchor = readonly [session: number, value: number];

/** Passa pelos pontos `[pregão, valor]` numa curva suave. */
const smooth = (points: readonly Anchor[], session: number) => {
  const index = Math.max(0, points.findIndex(([at]) => at >= session) - 1);
  const [from, start] = points[index]!;
  const [to, end] = points[index + 1] ?? points[index]!;
  const progress = to === from ? 0 : (session - from) / (to - from);
  return lerp(start, end, (1 - Math.cos(Math.PI * clamp(progress))) / 2);
};

/** Ruído com semente: o mesmo traçado em toda abertura da cena. */
const jitter = (session: number, seed: number) => {
  const x = Math.sin((session + 1) * 12.9898 + seed * 78.233) * 43758.5453;
  return x - Math.floor(x) - 0.5;
};

/** A cota que a cena abre: o que há dentro dela, os preços pagos e os pregões de cada acontecimento. */
export const FUND_PREMIUM = {
  inside: { stocks: 60, fixedIncome: 37, cash: 3 },
  high: 110,
  low: 90,
  sessions: 72,
  /** A compra com ágio, a volta ao valor justo, a compra com deságio e a segunda volta. */
  bought: 22,
  returned: 40,
  cheap: 52,
  recovered: 72,
} as const;

export function fundPremiumExample() {
  const { inside, high, low, sessions, bought, returned, cheap, recovered } = FUND_PREMIUM;
  const fair = sum(Object.values(inside));
  const kept: readonly number[] = [0, bought, returned, cheap, recovered];
  // Nos pregões dos acontecimentos o valor é exato; nos outros, o ruído dá o traçado
  const series = (points: readonly Anchor[], size: number, seed: number) =>
    Array.from(
      { length: sessions + 1 },
      (_, session) => smooth(points, session) + (kept.includes(session) ? 0 : jitter(session, seed) * size),
    );

  return {
    fair,
    price: series(
      [
        [0, fair],
        [6, 101],
        [14, 106],
        [bought, high],
        [28, 108.6],
        [34, 104.4],
        [returned, fair],
        [46, 94.2],
        [cheap, low],
        [58, 91.8],
        [66, 97],
        [recovered, fair],
      ],
      1.5,
      3,
    ),
    worth: series(
      [
        [0, fair],
        [11, 100.7],
        [bought, fair],
        [31, 99.4],
        [returned, fair],
        [cheap, fair],
        [62, 100.8],
        [recovered, fair],
      ],
      0.5,
      5,
    ),
    premium: high / fair - 1,
    discount: 1 - low / fair,
    highRatio: high / fair,
    lowRatio: low / fair,
    /** O resultado por cota de quem comprou com ágio e de quem comprou com deságio, na volta ao valor justo. */
    highResult: fair - high,
    lowResult: fair - low,
    highReturn: fair / high - 1,
    lowReturn: fair / low - 1,
  };
}

// Taxa de administração

export const FUND_MANAGEMENT_FEE = {
  initial: 10_000,
  rate: 0.015,
  /** O mês sem caixa: o que há para pagar a taxa e o que entra depois. */
  cash: 5,
  income: 30,
} as const;

/** O desenho dos doze meses de cada ano e quanto a carteira fecha nele, antes da taxa. */
const YEARS = {
  good: {
    shape: [0.02, 0.006, 0.018, -0.011, 0.016, 0.014, 0.004, 0.022, -0.013, 0.012, 0.015, 0.012],
    total: 0.12,
  },
  bad: {
    shape: [-0.012, 0.008, -0.021, -0.016, 0.009, -0.02, -0.013, -0.024, 0.011, -0.018, -0.014, -0.012],
    total: -0.12,
  },
} as const;

/** Um ano de carteira com a taxa cobrada mês a mês sobre o patrimônio, em centavos inteiros. */
function chargedYear({ shape, total }: { shape: readonly number[]; total: number }) {
  const { initial, rate } = FUND_MANAGEMENT_FEE;
  const gross = shape.reduce((product, month) => product * (1 + month), 1);
  const factor = ((1 + total) / gross) ** (1 / shape.length);
  const values: number[] = [initial];
  const fees: number[] = [];
  for (const month of shape) {
    const grown = values.at(-1)! * (1 + month) * factor;
    const fee = Math.floor(((grown * rate) / 12) * 100) / 100;
    fees.push(fee);
    values.push(grown - fee);
  }
  return { values, fees, fee: sum(fees), end: values.at(-1)! };
}

export function fundManagementFeeExample() {
  const { initial, rate, cash, income } = FUND_MANAGEMENT_FEE;
  const monthly = (initial * rate) / 12;
  const paid = Math.min(cash, monthly);
  const owed = monthly - paid;
  return {
    yearly: initial * rate,
    monthly,
    good: chargedYear(YEARS.good),
    bad: chargedYear(YEARS.bad),
    paid,
    owed,
    left: income - owed,
    /** Quantos pontos acima do CDI a carteira precisa render para a cota empatar com ele. */
    pointsToMatch: rate * 100,
  };
}

// Rendimento

export const FUND_INCOME = {
  profit: 20_000,
  quotas: 10_000,
  payoutRate: 0.95,
  /** O valor da cota no começo de janeiro e logo depois do pagamento de cada mês. */
  after: [100, 100.1, 100.9, 101.3, 102.4, 102.9, 103.2, 104.3, 104.9, 105.4, 106.7, 107.2, 108],
  /** O pago por cota de fevereiro a dezembro; o de janeiro sai da conta do lucro. */
  laterPayouts: [0.4, 0.35, 0.5, 0, 0.45, 0.3, 0.55, 0.25, 0.6, 0.3, 0.4],
} as const;

export function fundIncomeExample() {
  const { profit, quotas, payoutRate, after, laterPayouts } = FUND_INCOME;
  const start = after[0];
  const end = after[12];
  const perQuota = profit / quotas;
  const payout = perQuota * payoutRate;
  const paid = [payout, ...laterPayouts];
  const received = running(paid);
  const totalReceived = received.at(-1)!;
  const priceGain = end - start;
  return {
    start,
    end,
    perQuota,
    payout,
    /** A cota com o lucro do primeiro mês, antes e depois de pagar o rendimento. */
    top: start + perQuota,
    afterPayment: start + perQuota - payout,
    /** A cota logo antes de cada pagamento. */
    before: paid.map((value, month) => after[month + 1]! + value),
    /** O que já caiu no caixa depois de cada mês; a posição 0 é o começo do ano. */
    received,
    totalReceived,
    priceGain,
    totalGain: totalReceived + priceGain,
    incomeReturn: totalReceived / start,
    priceReturn: priceGain / start,
    totalReturn: (totalReceived + priceGain) / start,
  };
}

// Fusão de gestoras

export const FUND_MERGER = {
  gone: { name: "Ipê", quotas: 1_000, price: 40 },
  kept: { name: "Jatobá", quotas: 800, price: 125 },
  /** As suas cotas e as que saem pelo voto, todas da gestora que some. */
  yours: 100,
  against: 300,
  /** O dinheiro que as duas gestoras têm para pagar quem sai. */
  cash: 9_000,
} as const;

export function fundMergerExample() {
  const { gone, kept, yours, against, cash } = FUND_MERGER;
  const goneWorth = gone.quotas * gone.price;
  const keptWorth = kept.quotas * kept.price;
  const total = goneWorth + keptWorth;
  const newQuotas = goneWorth / kept.price;
  const yourWorth = yours * gone.price;
  const exits = against * gone.price;
  return {
    goneWorth,
    keptWorth,
    total,
    /** Quantas cotas da que fica vale uma cota da que some. */
    swap: gone.price / kept.price,
    newQuotas,
    quotas: kept.quotas + newQuotas,
    priceAfter: total / (kept.quotas + newQuotas),
    yourWorth,
    yourQuotas: yourWorth / kept.price,
    exits,
    missing: exits - cash,
  };
}
