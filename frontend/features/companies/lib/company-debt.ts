import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayIsoDate, displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { CompanyDebt, CompanyDebtMaturity, CompanySummary, CreditGrade, DebentureClaim } from "@/types";

/** Os prazos que a emissão oferece, em meses: de 2 a 5 anos. */
export const DEBT_TERMS = [24, 36, 48, 60] as const;
export type DebtTerm = (typeof DEBT_TERMS)[number];

/** "CDI + 2,50% ao ano": o que a debênture paga com a nota de hoje. */
export const spreadLabel = (spread: string) => `CDI + ${displayPercent(spread)} ao ano`;

/** O motivo de a emissão não sair, ou nulo quando ela cabe no que a empresa ainda pode dever sem cair para a nota que não emite. */
export function issueRefusal(
  volume: number,
  debt: Pick<CompanyDebt, "available">,
  gradeAfter?: CreditGrade,
): string | null {
  if (volume <= 0) return null;
  const available = Number(debt.available);
  if (available <= 0) return "A empresa já deve o máximo que o mercado aceita hoje.";
  if (volume > available) return `Passa do limite: a empresa ainda pode emitir até ${displayMoney(available)}.`;
  if (gradeAfter === "CCC")
    return "Com essa emissão a nota da empresa cairia para CCC, e com essa nota não se emite debênture. Emita menos.";
  return null;
}

/** O que o dono lê sobre o próximo vencimento: se o caixa de hoje cobre e quando o pagamento sai. */
export function maturityStory(maturity: CompanyDebtMaturity): string {
  const when = maturity.before_revenue
    ? "Vence no primeiro pregão do mês: a empresa paga antes de entrar o faturamento do mês que fechou."
    : "A empresa paga no pregão do vencimento, com o caixa que tiver no dia.";
  if (Number(maturity.shortfall) <= 0) return `${when} O caixa de hoje cobre o pagamento.`;
  return `${when} Faltam ${displayMoney(maturity.shortfall)} no caixa de hoje: sem eles no dia, a empresa quebra e os credores repartem o que a liquidação render.`;
}

/** As notas da melhor para a pior; a posição diz se a emissão piora a nota. */
const GRADE_ORDER: CreditGrade[] = ["AAA", "AA", "A", "BBB", "BB", "B", "CCC", "D"];
export const gradeDrops = (before: CreditGrade, after: CreditGrade) =>
  GRADE_ORDER.indexOf(after) > GRADE_ORDER.indexOf(before);

/** Quanto os credores receberam do que a empresa quebrada devia. */
export function liquidationStory({ owed, paid }: NonNullable<CompanySummary["liquidation"]>): string {
  if (Number(owed) <= 0) return "Ela não devia nada em debêntures: não havia credor a pagar.";
  const share = displayPercent(Number(paid) / Number(owed), 0);
  return `Os credores receberam ${displayMoney(paid)} de ${displayMoney(owed)}, ${share} do que ela devia.`;
}

/** O que o credor lê da sua parte num calote: quanto devia, quanto recebeu ou até quando espera. */
export function claimStory(claim: DebentureClaim): string {
  const owed = displayMoney(claim.owed);
  if (claim.paid !== null) {
    const tax = Number(claim.tax ?? 0);
    const received = Number(claim.paid) + tax;
    const share = Number(claim.owed) > 0 ? received / Number(claim.owed) : 0;
    const story = `A empresa devia ${owed} a você. A liquidação pagou ${displayMoney(received)}, ${displayPercent(share, 0)} do que ela devia.`;
    if (tax <= 0) return story;
    return `${story} Com ${displayMoney(tax)} de IR sobre o rendimento, entraram ${displayMoney(claim.paid)} no seu caixa.`;
  }
  return `A empresa devia ${owed} a você. A liquidação vende o que ela tinha e paga os credores até ${displayIsoDate(claim.settles_on)}, com o que essa venda render.`;
}

export const COMPANY_GRADE: MetricInfo = {
  label: "Nota de risco",
  description: "O quanto o mercado confia que a empresa paga o que deve",
  definition:
    "Vai de AAA, a mais segura, a CCC, a de maior risco de calote. Sai de quantas vezes o lucro operacional dos últimos 12 meses paga os juros. Antes de 12 meses de vida, sai da dívida sobre o patrimônio.",
  example: "Ex.: lucro operacional de R$ 80.000 em 12 meses e R$ 20.000 de juros pagam os juros 4 vezes: nota A.",
  reading: "Nota pior paga taxa maior. Emitir mais dívida aumenta os juros e pode derrubar a nota.",
  format: (value) => String(value),
};

export const DEBT_LIMIT: MetricInfo = {
  label: "Limite de dívida",
  description: "O máximo que a empresa pode dever em debêntures hoje",
  definition: "É o dobro do patrimônio da empresa. O que já está emitido, vendido ou ainda à venda, ocupa parte dele.",
  example: "Ex.: patrimônio de R$ 100.000 dá limite de R$ 200.000. Com R$ 50.000 já emitidos, cabem mais R$ 150.000.",
  reading:
    "Sobe com o patrimônio: lucro que fica na empresa aumenta o limite, e prejuízo o encolhe. Com nota CCC a empresa não emite.",
  format: (value) => displayMoney(value),
};

export const DEBT_OUTSIDE_INVESTORS: MetricInfo = {
  label: "A investidores de fora",
  description: "O que os investidores de fora da sala compraram da emissão",
  definition:
    "A sala compra primeiro. Até o fim do mês em que a emissão fica à venda, os investidores de fora levam, aos poucos, uma parte do que sobrou: quase tudo com nota boa, quase nada com nota ruim.",
  example:
    "Ex.: emissão de R$ 20.000 com R$ 5.000 vendidos à sala e nota A: eles levam cerca de R$ 10.500 até o fim do mês.",
  reading: "O dinheiro deles é o mesmo que compra as ações das empresas: o que vai para a dívida não vai para elas.",
  format: (value) => displayMoney(value),
};
