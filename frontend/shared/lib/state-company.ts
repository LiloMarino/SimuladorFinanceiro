import { displayPoints } from "@/shared/lib/budget-metrics";
import { displayPercent } from "@/shared/lib/utils/display";
import type { DividendPolicy, StateCompanySize, StateControl, StateLever, StateOrderPreview } from "@/types";

export const SIZE_LABEL: Record<StateCompanySize, string> = {
  SMALL: "Pequena",
  MEDIUM: "Média",
  LARGE: "Grande",
};

// "Porte" é masculino, e SIZE_LABEL concorda com "empresa"
const SIZE_AFTER_PORTE: Record<StateCompanySize, string> = {
  SMALL: "pequeno",
  MEDIUM: "médio",
  LARGE: "grande",
};

export const sizeLabel = (size: StateCompanySize) => SIZE_AFTER_PORTE[size];

export const POLICY_LABEL: Record<DividendPolicy, string> = {
  REINVEST: "Reinvestir",
  NORMAL: "Normal",
  SQUEEZE: "Espremer",
};

const MINUS = "−";

const CONTROL_PERCENT: Record<StateControl, number> = { NONE: 0, P5: 5, P10: 10, P15: 15, P20: 20 };

export const controlPercent = (control: StateControl) => CONTROL_PERCENT[control];

/** O degrau como o jogador lê: "Sem controle" ou "10%". */
export const stepLabel = (control: StateControl) =>
  control === "NONE" ? "Sem controle" : `${controlPercent(control)}%`;

/** O que cada política faz com a empresa e a ação. */
export const POLICY_NOTE: Record<DividendPolicy, string> = {
  REINVEST: "A empresa cresce mais: em 4 anos, a ação tende a valer mais",
  NORMAL: "Equilibra o caixa da empresa e o do Tesouro",
  SQUEEZE: "A empresa cresce menos: em 4 anos, a ação tende a valer menos",
};

/** Uma casa decimal quando o número cabe nela (0,5; 1,0) e duas quando não (0,25; 0,75). */
const digitsFor = (points: number) => (Number.isInteger(Math.round(points * 100) / 10) ? 1 : 2);

export function pointsNumber(points: number) {
  const digits = digitsFor(points);
  return points.toLocaleString("pt-BR", { minimumFractionDigits: digits, maximumFractionDigits: digits });
}

/** Os pontos de IPCA por extenso: "0,5 ponto", "1,5 ponto", "2,0 pontos". */
export const pointsLabel = (points: number | string) => displayPoints(Number(points), digitsFor(Number(points)));

/** O que um degrau do controle faz: o efeito no índice (ou no juro, no banco) e o corte no dividendo. */
export function stepEffect(step: StateOrderPreview["steps"][number], lever: StateLever | null) {
  if (step.control === "NONE") return null;
  const bank = lever === "BANK";
  const points = Number(bank ? step.credit_points : step.held_points);
  return {
    main: `${bank ? "juro" : "IPCA"} ${MINUS}${pointsNumber(points)}`,
    dividend: `div. ${MINUS}${displayPercent(1 - Number(step.dividend_factor), 0)}`,
  };
}

/** Os pontos em uso e o teto: "0,7 de 1,5 ponto". */
export const capLabel = (held: string | number, cap: string | number) =>
  `${pointsNumber(Number(held))} de ${pointsLabel(cap)}`;
