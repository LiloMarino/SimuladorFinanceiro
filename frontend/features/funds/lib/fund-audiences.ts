import { capitalize } from "@/shared/lib/utils";
import { displayList, displayPercent } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";

type Audiences = NonNullable<FundDetails["audiences"]>;
type Audience = Audiences["attracts"][number];
type InvestorMoney = NonNullable<FundDetails["investor_money"]>;
type InvestorGroup = InvestorMoney["groups"][number];

export const AUDIENCE_LABELS: Record<Audience, string> = {
  income: "Quem busca renda",
  growth: "Quem busca crescimento",
};

/** As cores do dinheiro dos investidores na rosca e nas barras: os dois públicos, o já em cotas e o que não aceita o tipo. */
export const INVESTOR_MONEY_COLORS = {
  growth: "var(--chart-1)",
  income: "var(--chart-2)",
  invested: "color-mix(in srgb, var(--muted-foreground) 50%, var(--card))",
  refused: "color-mix(in srgb, var(--muted-foreground) 20%, var(--card))",
};

export const INVESTOR_GROUP_COLORS: Record<InvestorGroup["group"], string> = {
  GROWTH: "var(--chart-1)",
  INCOME_ANY: "var(--chart-2)",
  INCOME_STOCK: "color-mix(in srgb, var(--chart-2) 72%, var(--card))",
  INCOME_CONSERVATIVE: "color-mix(in srgb, var(--chart-2) 46%, var(--card))",
};

/**
 * Onde está o dinheiro que os investidores já aplicaram: as gestoras e, com ação na bolsa, os bancos e as empresas.
 * `names` diz quem recebeu, `holdings` o que eles têm na mão.
 */
export function investedPlaces({ bank_shares, company_shares }: Pick<InvestorMoney, "bank_shares" | "company_shares">) {
  const issuers = [...(bank_shares ? ["bancos"] : []), ...(company_shares ? ["empresas"] : [])];
  return {
    shares: issuers.length > 0,
    names: displayList(["gestoras", ...issuers]),
    holdings: issuers.length > 0 ? `cotas de gestoras e ações de ${displayList(issuers)}` : "cotas de gestoras",
  };
}

const percent = (value: string | number, digits = 1) => displayPercent(value, digits, { trim: true });

/** "no teto da sala", ou a fração do teto em que a taxa está. */
const capText = (fraction: number | null) =>
  fraction !== null && fraction < 1 ? `a ${percent(fraction, 0)} do teto da sala` : "no teto da sala";

// Os meses de rendimento fechados com que quem busca renda começa a julgar a gestora
const INCOME_MIN_MONTHS = 3;

const months = (count: number) => `${count} ${count === 1 ? "mês" : "meses"}`;

/** Por que o público de renda ainda não julga a gestora: faltam meses de rendimento fechados. */
function shortHistoryText(count: number) {
  if (count === 0) {
    return "Nenhum mês de rendimento fechou ainda, e quem busca renda só julga a gestora a partir do terceiro.";
  }
  const closed = count === 1 ? "fechado" : "fechados";
  return `Com ${months(count)} de rendimento ${closed}, quem busca renda ainda não julga a gestora: isso começa no terceiro.`;
}

/** O que cada público vê na gestora: o que atrai o preferido e o que mais afasta o outro. */
export function audienceReasons(audiences: Audiences): Record<Audience, string> {
  const { attracts } = audiences;
  return {
    growth: attracts.includes("growth") ? growthAppeal(audiences) : dragText(audiences),
    income: attracts.includes("income") ? incomeAppeal(audiences) : dragText(audiences),
  };
}

/** O que a gestora oferece a quem busca crescimento. */
const growthAppeal = ({ management_fee, performance_fee, distribution_rate }: Audiences) =>
  `Guarda ${percent(1 - Number(distribution_rate), 0)} do lucro na gestora e cobra ${percent(management_fee)} de administração e ${percent(performance_fee)} de performance.`;

/** O que a gestora oferece a quem busca renda. */
function incomeAppeal(audiences: Audiences) {
  if (audiences.income_months < INCOME_MIN_MONTHS) {
    return shortHistoryText(audiences.income_months);
  }
  return `Pagou rendimento em ${audiences.income_paid_months} dos últimos ${months(audiences.income_months)}: ${percent(audiences.income_yield)}, contra ${percent(audiences.income_cdi)} do CDI.`;
}

/** O que mais afasta o público que não é o preferido. */
function dragText(audiences: Audiences) {
  const cap = capText(audiences.drag_cap_fraction);
  switch (audiences.drag) {
    case "MANAGEMENT_FEE":
      return `A taxa de administração de ${percent(audiences.management_fee)} ao ano, ${cap}, afasta quem busca crescimento.`;
    case "PERFORMANCE_FEE":
      return `A taxa de performance de ${percent(audiences.performance_fee)}, ${cap}, afasta quem busca crescimento.`;
    case "DISTRIBUTION":
      return `Distribuir ${percent(audiences.distribution_rate, 0)} do lucro afasta quem busca crescimento, que prefere o dinheiro guardado na gestora.`;
    case "MISSED_MONTHS":
      if (audiences.income_paid_months === 0) {
        return `Não pagou rendimento nos últimos ${months(audiences.income_months)}, e quem busca renda quer todo mês.`;
      }
      return `Pagou rendimento em ${audiences.income_paid_months} dos últimos ${months(audiences.income_months)}, e quem busca renda quer todo mês.`;
    case "LOW_YIELD":
      return `Pagou ${percent(audiences.income_yield)} em ${months(audiences.income_months)}, contra ${percent(audiences.income_cdi)} do CDI, e quem busca renda quer um rendimento perto do CDI.`;
    case "SHORT_HISTORY":
      return shortHistoryText(audiences.income_months);
    default:
      return "";
  }
}

/** O começo do título da sobra: antes de a gestora ir ao mercado, com o desempenho que a conta supõe. */
export const leftoverLead = ({ assumed_performance }: Pick<Audiences, "assumed_performance">) =>
  assumed_performance === null
    ? "De cada R$ 100 que sobrarem numa emissão"
    : `Se a gestora render ${percent(assumed_performance, 0)} acima do CDI, de cada R$ 100 que sobrarem numa emissão`;

/** De cada R$ 100 da sobra, o que cada público compra (`buys`) da parte que é dele (`of`), em reais inteiros. */
export function leftoverPer100({
  income_share,
  income_reach,
  income_interest,
  growth_interest,
}: Pick<Audiences, "income_share" | "income_reach" | "income_interest" | "growth_interest">) {
  const side = (part: number, interest: number) => ({
    buys: Math.round(part * interest * 100),
    of: Math.round(part * 100),
  });
  const growth = side(1 - income_share, growth_interest);
  const income = side(income_share * income_reach, income_interest);
  const buys = growth.buys + income.buys;
  return { growth, income, buys, unsold: 100 - buys };
}

const sumOf = (groups: InvestorGroup[], field: "total" | "free") =>
  groups.reduce((sum, group) => sum + Number(group[field]), 0);

/** A conta do dinheiro livre: o total, menos o que já está em cotas, menos o livre de quem não aceita o tipo da gestora. */
export function investorMoneyAccount({ total, free, groups }: Pick<InvestorMoney, "total" | "free" | "groups">) {
  const reached = groups.filter((group) => group.reached);
  const growth = sumOf(
    reached.filter((group) => group.audience === "growth"),
    "free",
  );
  return {
    total: Number(total),
    invested: sumOf(groups, "total") - sumOf(groups, "free"),
    refused: sumOf(
      groups.filter((group) => !group.reached),
      "free",
    ),
    free: Number(free),
    growth,
    income: Number(free) - growth,
  };
}

export const INVESTOR_GROUP_LABELS: Record<InvestorGroup["group"], string> = {
  GROWTH: "Crescimento, qualquer tipo",
  INCOME_ANY: "Renda, qualquer tipo",
  INCOME_STOCK: "Renda, até Ações",
  INCOME_CONSERVATIVE: "Renda, só Conservadora",
};

const REFUSING_LABELS: Partial<Record<InvestorGroup["group"], string>> = {
  INCOME_STOCK: "quem aceita só até Ações",
  INCOME_CONSERVATIVE: "quem aceita só Conservadora",
};

/** De quem é o dinheiro que não aceita o tipo da gestora: "Quem aceita só até Ações e quem aceita só Conservadora". */
export function refusingGroupsText(groups: Pick<InvestorGroup, "group" | "reached">[]) {
  const names = groups.flatMap(({ group, reached }) => (reached ? [] : (REFUSING_LABELS[group] ?? [])));
  return capitalize(names.join(" e "));
}

/** O tamanho de cada grupo no dinheiro todo e quanto dele a gestora alcança. */
export function investorReach(groups: InvestorMoney["groups"]) {
  const total = sumOf(groups, "total");
  const reached = sumOf(
    groups.filter((group) => group.reached),
    "total",
  );
  const fraction = (value: number) => (total > 0 ? value / total : 0);
  return {
    groups: groups.map((group) => ({
      ...group,
      total: Number(group.total),
      fraction: fraction(Number(group.total)),
    })),
    reached,
    reachedFraction: fraction(reached),
    missed: total - reached,
    missedFraction: fraction(total - reached),
  };
}
