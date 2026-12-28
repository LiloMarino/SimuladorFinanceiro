import type { MonthlyValue } from "@/shared/lib/monthly-split";
import { displayMoney, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import type { BankHistory, BankPanel } from "@/types";
import { monthLines } from "./bank-month";

type Month = BankHistory["months"][number];

export type HistoryWindow = "year" | "all";

/** Os meses da janela: os 12 últimos ou todos desde a fundação. */
export const windowed = <T>(items: readonly T[], window: HistoryWindow) =>
  window === "year" ? items.slice(-12) : [...items];

/** A parte do crédito com parcela vencida no fim de cada mês, a partir do primeiro mês que a guarda. */
export function lateSeries(months: readonly Month[]) {
  const first = months.findIndex((month) => month.overdue !== null);
  if (first === -1) return [];
  return months.slice(first).map((month) => ({
    month: month.month,
    late: month.overdue === null || Number(month.credit) <= 0 ? null : Number(month.overdue) / Number(month.credit),
  }));
}

/** O mês de maior atraso; nulo sem atraso nenhum. */
export function worstLate(series: ReturnType<typeof lateSeries>) {
  return series.reduce<{ month: string; late: number } | null>(
    (worst, { month, late }) => (late !== null && late > (worst?.late ?? 0) ? { month, late } : worst),
    null,
  );
}

/** Os anos com mês fechado, do mais antigo ao mais recente. */
export const closedYears = (months: readonly Month[]) => [
  ...new Set(months.map((month) => Number(month.month.slice(0, 4)))),
];

const ofYear = (months: readonly Month[], year: number) =>
  months.filter((month) => Number(month.month.slice(0, 4)) === year);

/** O que o ano fechou: lucro, dividendos e quantos meses. */
export function yearSummary(months: readonly Month[], year: number) {
  const closed = ofYear(months, year);
  return {
    profit: closed.reduce((total, month) => total + Number(month.profit), 0),
    payout: closed.reduce((total, month) => total + Number(month.payout), 0),
    closed: closed.length,
  };
}

/** Os meses como as barras de lucro leem: o total, a parte paga em dividendos e o calote. */
export const profitBars = (months: readonly Month[]): MonthlyValue[] =>
  months.map((month) => ({
    month: month.month,
    total: Number(month.profit),
    part: Number(month.payout),
    extra: Number(month.losses),
  }));

/** Os dividendos dos últimos 12 meses sobre o valor do banco na bolsa; nulo fora dela ou sem mês fechado. */
export function dividendYield(
  months: readonly Month[],
  price: BankPanel["price"],
  quotas: BankPanel["quotas"],
): number | null {
  const worth = Number(price ?? 0) * Number(quotas);
  if (price === null || worth <= 0 || months.length === 0) return null;
  return months.slice(-12).reduce((total, month) => total + Number(month.payout), 0) / worth;
}

type ResultLine = ReturnType<typeof monthLines>[number];

/** A conta do lucro do ano: as linhas do mês somadas nos meses fechados; vazia sem nenhum. */
export function yearLines(months: readonly Month[], year: number) {
  const [first = [], ...rest] = ofYear(months, year).map((month) => [...monthLines({ month, tax: month.tax })]);
  return rest.reduce<ResultLine[]>(
    (totals, lines) => totals.map((total, index) => ({ ...total, value: total.value + (lines[index]?.value ?? 0) })),
    first,
  );
}

const EXPENSES = { losses: "O calote", operating: "O custo de funcionamento", tax: "O imposto" } as const;

/** A maior causa do prejuízo do ano, em uma frase; nulo quando o ano não está no prejuízo. */
export function lossSentence(lines: readonly Pick<ResultLine, "key" | "value">[]): string | null {
  const amount = (key: ResultLine["key"]) => lines.find((line) => line.key === key)?.value ?? 0;
  // A folga de meio centavo absorve o resto da soma em ponto flutuante
  if (lines.reduce((total, line) => total + line.value, 0) > -0.005) return null;

  // O juro que sobra: o dos empréstimos e o do caixa, menos o pago a quem aplicou
  const spread = amount("received") + amount("cash") + amount("paid");
  const [subject, spent] = (Object.keys(EXPENSES) as (keyof typeof EXPENSES)[])
    .map((key) => [EXPENSES[key], -amount(key)] as const)
    .reduce((biggest, expense) => (expense[1] > biggest[1] ? expense : biggest));

  if (-spread >= spent) return `O banco pagou ${displayMoney(-spread)} de juro a mais do que recebeu.`;
  const took = `${subject} levou ${displayMoney(spent)}`;
  if (spread < 0) return `${took}, e o juro recebido nem cobriu o pago.`;
  if (spent > spread) return `${took}, mais do que a diferença entre o juro recebido e o pago.`;
  return `${took}, o maior gasto: somado aos outros, passa da diferença entre o juro recebido e o pago.`;
}

/** O juro de um mês sobre o saldo médio, ao ano por juro composto; nulo sem saldo. */
const yearlyRate = (interest: number, balance: number) => (balance > 0 ? (1 + interest / balance) ** 12 - 1 : null);

/**
 * O juro médio cobrado dos empréstimos e o pago a quem aplicou, mês a mês. O saldo médio é o do fim do mês anterior com
 * o do próprio mês, e `spread` é a diferença em pontos percentuais, com os dois juros na casa que a tela mostra.
 */
export function rateSeries(months: readonly Month[]) {
  const raised = (month: Month) => Number(month.deposits) + Number(month.securities);
  return months.map((month, index) => {
    const previous = months[index - 1];
    const charged = previous
      ? yearlyRate(Number(month.interest_income), (Number(previous.credit) + Number(month.credit)) / 2)
      : null;
    const paid = previous
      ? yearlyRate(
          Number(month.deposit_interest) + Number(month.securities_interest),
          (raised(previous) + raised(month)) / 2,
        )
      : null;
    const spread =
      charged === null || paid === null ? null : (Math.round(charged * 1000) - Math.round(paid * 1000)) / 10;
    return { month: month.month, charged, paid, spread };
  });
}

/** Pontos percentuais escritos ("12,3 pontos"). */
export const displayPoints = (points: number) =>
  `${displayNumber(points, 1)} ${Math.abs(points) < 2 ? "ponto" : "pontos"}`;

/** Os juros do último mês fechado em uma frase. */
export function rateSentence(series: ReturnType<typeof rateSeries>): string {
  const last = series.at(-1);
  if (!last || series.length < 2) return "A conta começa no segundo mês fechado.";
  const { charged, paid, spread } = last;
  const rate = (value: number) => displayPercent(value, 1);
  const intro = "No último mês fechado, o banco";
  if (charged === null) {
    return paid === null
      ? `${intro} não tinha empréstimos nem dinheiro aplicado.`
      : `${intro} pagou ${rate(paid)} ao ano a quem aplicou e não tinha empréstimos.`;
  }
  if (paid === null || spread === null) {
    return `${intro} cobrou ${rate(charged)} ao ano e não tinha dinheiro aplicado.`;
  }
  const difference =
    spread < 0 ? `pagou ${displayPoints(-spread)} a mais do que cobrou` : `${displayPoints(spread)} de diferença`;
  return `${intro} cobrou ${rate(charged)} ao ano e pagou ${rate(paid)}: ${difference}.`;
}
