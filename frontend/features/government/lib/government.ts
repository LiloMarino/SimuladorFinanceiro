import { addDays, differenceInCalendarDays, format } from "date-fns";
import { displayDayMonth, displayMoneyCompact, displayPercent, parseLocalDate } from "@/shared/lib/utils/display";
import type {
  GovernmentApproval,
  GovernmentMeasure,
  GovernmentPanel,
  MeasureKind,
  MeasurePreview,
  MeasureStatus,
  PartyCandidate,
  ProposeMeasureRequest,
} from "@/types";
import type { SpendingKind } from "@/shared/lib/spending-kinds";

const MINUS = "−";

/** As medidas das estatais e do Fundo Soberano têm diálogo próprio; as gerais são as de imposto e tabela. */
export type GeneralKind = Exclude<
  MeasureKind,
  | "SECTOR_EXEMPT"
  | "SECTOR_TAX"
  | "FOUND_STATE_COMPANY"
  | "PRIVATIZE_STATE_COMPANY"
  | "CONTRIBUTE_SOVEREIGN_FUND"
  | SpendingKind
>;

export const GENERAL_KINDS = [
  "STOCK_PROFIT_RATE",
  "DAY_TRADE_RATE",
  "STOCK_EXEMPTION",
  "FIXED_INCOME_TABLE",
  "LCI_LCA_RATE",
  "CONSUMPTION_TAX_RATE",
  "CORPORATE_INCOME_TAX_RATE",
  "PERSONAL_INCOME_TAX_RATE",
  "PAYROLL_TAX_RATE",
] as const satisfies readonly GeneralKind[];

export const isGeneral = (kind: MeasureKind): kind is GeneralKind => GENERAL_KINDS.includes(kind as GeneralKind);

/** Alíquota como o jogo escreve: 0.225 → "22,5%" e 0.15 → "15%". */
export function percentLabel(fraction: string | number) {
  return displayPercent(fraction, 1, { trim: true });
}

/** Pontos com sinal e o menos tipográfico: 4 → "+4", -1 → "−1". */
export function signedPoints(points: number) {
  if (points === 0) return "0";
  return `${points > 0 ? "+" : MINUS}${Math.abs(points)}`;
}

/** "Isenção até R$ 20 mil/mês": o teto mensal das vendas de ações sem IR. */
function exemptionLabel(limit: string | number) {
  return `até ${displayMoneyCompact(limit)}/mês`;
}

export function generalLabel(kind: GeneralKind, value: string) {
  switch (kind) {
    case "STOCK_PROFIT_RATE":
      return "Ações · vendas com lucro";
    case "DAY_TRADE_RATE":
      return "Ações · day trade";
    case "STOCK_EXEMPTION":
      return `Isenção de vendas ${exemptionLabel(value)}`;
    case "FIXED_INCOME_TABLE":
      return "Renda fixa · tabela regressiva";
    case "LCI_LCA_RATE":
      return "LCI e LCA";
    case "CONSUMPTION_TAX_RATE":
      return "Imposto sobre o consumo";
    case "CORPORATE_INCOME_TAX_RATE":
      return "IR das empresas";
    case "PERSONAL_INCOME_TAX_RATE":
      return "IR das pessoas";
    case "PAYROLL_TAX_RATE":
      return "Contribuição sobre a folha";
  }
}

/** O valor em vigor de um imposto geral: a alíquota, o teto da isenção ou a faixa da tabela. */
export function generalToday(kind: GeneralKind, value: string, top: string | null) {
  switch (kind) {
    case "STOCK_EXEMPTION":
      return Number(value) > 0 ? "Vale" : "Não vale";
    case "FIXED_INCOME_TABLE":
      return top !== null && Number(top) !== Number(value)
        ? `${percentLabel(top)} → ${percentLabel(value)}`
        : percentLabel(value);
    case "LCI_LCA_RATE":
      return Number(value) === 0 ? "Isentas" : percentLabel(value);
    default:
      return percentLabel(value);
  }
}

/** Dias que faltam até a medida valer; nunca negativo. */
export function daysUntil(today: string, day: string) {
  return Math.max(0, differenceInCalendarDays(parseLocalDate(day), parseLocalDate(today)));
}

/** O dia em que uma medida votada em `vote` passa a valer, depois da espera. */
export function effectiveDate(vote: string, vigenceDays: number) {
  return format(addDays(parseLocalDate(vote), vigenceDays), "yyyy-MM-dd");
}

export const STAGES: Record<
  MeasureStatus,
  { label: string; variant: "warning" | "info" | "destructive" | "secondary" }
> = {
  QUEUED: { label: "Na fila", variant: "warning" },
  APPROVED: { label: "Aprovada", variant: "info" },
  REJECTED: { label: "Rejeitada", variant: "destructive" },
  WITHDRAWN: { label: "Retirada", variant: "secondary" },
  DROPPED: { label: "Descartada", variant: "secondary" },
};

/** A coluna "Próximo passo" da fila, conforme a etapa da medida. */
export function nextStep(measure: GovernmentMeasure, today: string) {
  switch (measure.status) {
    case "QUEUED":
      return measure.vote_date ? `Congresso vota em ${displayDayMonth(measure.vote_date)}` : "Aguarda a votação";
    case "APPROVED":
      return measure.effective
        ? `Vale em ${displayDayMonth(measure.effective)} · faltam ${daysUntil(today, measure.effective)} dias`
        : "Vale após a espera";
    case "REJECTED":
      return measure.vote?.yes != null
        ? `Rejeitada por ${measure.vote.no} a ${measure.vote.yes}`
        : "Rejeitada pelo Congresso";
    default:
      return "";
  }
}

/** A medida de setor que dá desconto de IR: a isenção ou a alíquota abaixo da geral. */
export const isSectorBenefit = (measure: GovernmentMeasure) =>
  measure.kind === "SECTOR_EXEMPT" || Number(measure.value ?? 0) < 0;

/** A frase da linha de uma medida de setor: a alíquota nova e quando vale. */
export function sectorEffect(measure: GovernmentMeasure, baseRate: string, today: string) {
  if (measure.kind === "SECTOR_EXEMPT") return "IR 0% (isento)";
  const raised = Math.max(Number(baseRate) + Number(measure.value ?? 0), 0);
  const waiting = measure.effective !== null && measure.effective > today;
  if (waiting && measure.effective) {
    return `${percentLabel(baseRate)} → ${percentLabel(raised)} em ${displayDayMonth(measure.effective)}`;
  }
  return `IR ${percentLabel(raised)}`;
}

/** O setor ou o segmento que a medida atinge. */
export const measureTarget = (measure: GovernmentMeasure) => measure.segment ?? measure.sector ?? "";

/** Tom da aprovação: abaixo do piso é crítica, abaixo de 50 pede atenção. */
export function approvalTone(approval: Pick<GovernmentApproval, "value" | "floor">) {
  if (approval.value < approval.floor) return "destructive";
  if (approval.value < 50) return "warning";
  return "success";
}

/** Seta da variação da aprovação desde o mês anterior. */
export function approvalArrow(approval: Pick<GovernmentApproval, "value" | "previous">) {
  if (approval.previous === null || approval.previous === approval.value) return "";
  return approval.value > approval.previous ? "▲" : "▼";
}

/** Fechamentos abaixo do piso sobre o total que derruba o governo: "3 de 6 meses seguidos abaixo de 25%". */
export function lowStreakLabel(approval: Pick<GovernmentApproval, "low_streak" | "floor" | "impeachment_months">) {
  return `${approval.low_streak} de ${approval.impeachment_months} meses seguidos abaixo de ${approval.floor}%`;
}

/** Quem assume se o impeachment vier: o vice, ou o partido do computador com mais cadeiras. */
export function successionLabel(panel: Pick<GovernmentPanel, "term">) {
  const vice = panel.term?.vice;
  return vice ? `${vice.name}, a vice, assume` : "assume o partido do computador com mais cadeiras";
}

/** O governo do partido do computador: quem governa não é jogador, e o piso do impeachment não vale. */
export function isComputerGovernment(president: PartyCandidate | null) {
  return president !== null && president.nickname === null;
}

/** A carteira como fração do total: 0.34 → "34%". */
export function shareLabel(share: string | number) {
  return `${Math.round(Number(share) * 100)}%`;
}

/** O valor que o jogador digitou em %, como a fração que a API recebe: "22,5" → "0.225". */
export function rateToFraction(text: string) {
  const value = Number(text.replace(",", "."));
  return Number.isFinite(value) && text.trim() !== "" ? String(Math.round(value * 100) / 10000) : null;
}

// Metade de um ponto percentual por passo da barra de alíquota
export const RATE_SLIDER_STEP = 0.5;

/** A barra de uma medida: do piso ao teto, em pontos percentuais, no passo da barra. */
export type SliderRange = { min: number; max: number; step: number };

/** Uma fração decimal do servidor em pontos percentuais, sem a sobra do ponto flutuante: "0.4" → 40. */
const fractionToPoints = (fraction: string) => Math.round(Number(fraction) * 10000) / 100;

/** A barra da alíquota de um imposto: do piso ao teto do servidor; nulo no imposto sem teto. */
export function rateRange(row: Pick<GovernmentPanel["taxes"][number], "floor" | "limit">): SliderRange | null {
  if (row.limit === null) return null;
  return { min: fractionToPoints(row.floor), max: fractionToPoints(row.limit), step: RATE_SLIDER_STEP };
}

/** A régua da alíquota de um setor: de 0% (isento) à geral mais o teto de pontos que o servidor aceita. */
export function sectorRateRange(generalPoints: number, extraLimit: string): SliderRange {
  return {
    min: 0,
    max: Math.round((generalPoints + fractionToPoints(extraLimit)) * 100) / 100,
    step: RATE_SLIDER_STEP,
  };
}

/** O valor de hoje do imposto em pontos percentuais; na renda fixa, o topo da tabela. */
export function todayRatePoints(row: Pick<GovernmentPanel["taxes"][number], "kind" | "value" | "top_value">) {
  return fractionToPoints(row.kind === "FIXED_INCOME_TABLE" ? (row.top_value ?? row.value) : row.value);
}

/** Os pontos da barra como a fração que o servidor recebe: 12.5 → "0.125". */
export const pointsToFraction = (points: number) => String(Math.round(points * 100) / 10000);

/** O pedido da régua do setor: 0% isenta e qualquer outro ponto vira a distância da alíquota geral (geral 15% e régua 10% são -0.05). */
export function sectorRateRequest(
  points: number,
  generalPoints: number,
): Pick<ProposeMeasureRequest, "kind" | "value"> {
  if (points === 0) return { kind: "SECTOR_EXEMPT" };
  return { kind: "SECTOR_TAX", value: pointsToFraction(points - generalPoints) };
}

/** O que a posição da régua faz com o setor, em uma frase: isento, benefício abaixo da geral, a geral ou acima dela. */
export function sectorRateReading(points: number, generalPoints: number) {
  const general = percentLabel(generalPoints / 100);
  if (points === 0) return `${general} → 0% nas vendas com lucro: o setor fica isento.`;
  if (points < generalPoints)
    return `Benefício fiscal: o setor paga ${percentLabel(points / 100)} e os demais, ${general}.`;
  if (points === generalPoints) return `Igual à alíquota geral: o setor paga ${general} como os demais.`;
  return `O setor paga ${percentLabel(points / 100)}, ${percentLabel((points - generalPoints) / 100).replace("%", "")} pontos acima da geral (${general}).`;
}

/** O que a medida rascunhada faz no alvo da aprovação, em uma frase. */
export function impactSentence(preview: Pick<MeasurePreview, "impact">) {
  const points = Math.abs(preview.impact);
  const unit = points === 1 ? "ponto" : "pontos";
  if (preview.impact > 0) {
    return `Soma ${points} ${unit} ao alvo da aprovação geral quando passa a valer, pesado pelo tamanho de cada grupo. O efeito cai pela metade a cada 6 meses.`;
  }
  if (preview.impact < 0) {
    return `Tira ${points} ${unit} do alvo da aprovação geral quando passa a valer, pesado pelo tamanho de cada grupo. O efeito cai pela metade a cada 6 meses.`;
  }
  return "Não muda o alvo da aprovação geral: os grupos que gostam e os que não gostam se compensam.";
}
