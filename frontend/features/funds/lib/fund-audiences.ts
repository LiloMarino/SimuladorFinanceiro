import { displayPercent } from "@/shared/lib/utils/display";
import { RISK_TYPE_LABEL } from "@/shared/lib/fund-risk";
import type { FundDetails } from "@/types";

type Audiences = NonNullable<FundDetails["audiences"]>;

/** Os dados da gestora que as frases dos públicos leem. */
type AudienceFund = Pick<FundDetails, "management_fee" | "performance_fee" | "distribution_rate" | "leverage"> & {
  audiences: Audiences;
};

export const AUDIENCE_LABELS: Record<Audiences["attracts"][number], string> = {
  income: "Quem busca renda",
  growth: "Quem busca crescimento",
};

/** O público que a gestora mais atrai hoje: um, os dois no empate ou nenhum. */
export function attractedText({ attracts }: Audiences) {
  const [first, second] = attracts;
  if (first === undefined) return "Nenhum hoje";
  return second === undefined ? AUDIENCE_LABELS[first] : "Os dois por igual";
}

const percent = (value: string | number, digits = 1) => displayPercent(value, digits, { trim: true });

/** "no teto da sala", ou a fração do teto em que a taxa está. */
const capText = (fraction: number | null) =>
  fraction !== null && fraction < 1 ? `a ${percent(fraction, 0)} do teto da sala` : "no teto da sala";

const months = (count: number) => `${count} ${count === 1 ? "mês" : "meses"}`;

/** Por que o público de renda ainda não julga a gestora: faltam meses de rendimento fechados. */
function shortHistoryText(count: number) {
  if (count === 0) {
    return "Nenhum mês de rendimento fechou ainda, e quem busca renda só julga a gestora a partir do terceiro.";
  }
  const closed = count === 1 ? "fechado" : "fechados";
  return `Com ${months(count)} de rendimento ${closed}, quem busca renda ainda não julga a gestora: isso começa no terceiro.`;
}

/** A frase do que mais afasta o público que ficou de fora; nula no empate, em que nenhum fica. */
export function audienceReason({ audiences, ...fund }: AudienceFund) {
  if (audiences.attracts.length === 0) {
    return "A gestora não rende acima do CDI, e o formador de mercado não compra cota nova de quem não rende mais que ele.";
  }
  const cap = capText(audiences.drag_cap_fraction);
  switch (audiences.drag) {
    case "MANAGEMENT_FEE":
      return `A taxa de administração de ${percent(fund.management_fee)} ao ano, ${cap}, afasta quem busca crescimento.`;
    case "PERFORMANCE_FEE":
      return `A taxa de performance de ${percent(fund.performance_fee)}, ${cap}, afasta quem busca crescimento.`;
    case "DISTRIBUTION":
      return `Distribuir ${percent(fund.distribution_rate, 0)} do lucro afasta quem busca crescimento, que prefere o dinheiro guardado na gestora.`;
    case "MISSED_MONTHS":
      if (audiences.income_paid_months === 0) {
        return `Não pagou rendimento nos últimos ${months(audiences.income_months)}, e quem busca renda quer todo mês.`;
      }
      return `Pagou rendimento em ${audiences.income_paid_months} dos últimos ${months(audiences.income_months)}, e quem busca renda quer todo mês.`;
    case "LOW_YIELD":
      return `Pagou ${percent(audiences.income_yield)} em ${months(audiences.income_months)}, contra ${percent(audiences.income_cdi)} do CDI, e quem busca renda quer um rendimento perto do CDI.`;
    case "SHORT_HISTORY":
      return shortHistoryText(audiences.income_months);
    case "RISK_TYPE":
      return `O tipo ${RISK_TYPE_LABEL[fund.leverage.risk_type]}, que deixa prender até ${percent(fund.leverage.limit, 0)} do patrimônio em operações alavancadas, afasta quem busca renda, que prefere menos risco.`;
    default:
      return null;
  }
}
