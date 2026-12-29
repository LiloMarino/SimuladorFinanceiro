import { z } from "zod";
import { FUND_NAME_MAX_LENGTH, FUND_NAME_MIN_LENGTH } from "@/shared/lib/fund-ticker";
import { displayDecimal } from "@/shared/lib/utils/display";
import type { VentureKind } from "@/types";

/** A porcentagem digitada ("1,5") em pontos; `NaN` enquanto o texto não é um número. */
export const fieldToPoints = (field: string) => (field.trim() === "" ? NaN : Number(field.replace(",", ".")));

/** A fração do servidor ("0.3000") em pontos percentuais (30). */
export const shareToPoints = (share: string) => Number((Number(share) * 100).toFixed(2));

/** A fração do servidor ("0.0150") como o campo mostra ("1,5"). */
export const shareToPercentField = (share: string) => displayDecimal(shareToPoints(share));

/** A porcentagem do campo na fração da API, com quatro casas ("0.0150"). */
export const fieldToShare = (field: string) => (fieldToPoints(field) / 100).toFixed(4);

/** O campo de porcentagem aceita algarismos e uma vírgula, com até duas casas. */
export const cleanPercent = (value: string) => {
  const [whole = "", ...rest] = value
    .replace(/\./g, ",")
    .replace(/[^\d,]/g, "")
    .split(",");
  return rest.length === 0 ? whole.slice(0, 3) : `${whole.slice(0, 3)},${rest.join("").slice(0, 2)}`;
};

export const businessName = z
  .string()
  .trim()
  .min(FUND_NAME_MIN_LENGTH, `O nome tem de ${FUND_NAME_MIN_LENGTH} a ${FUND_NAME_MAX_LENGTH} letras.`)
  .max(FUND_NAME_MAX_LENGTH, `O nome vai até ${FUND_NAME_MAX_LENGTH} letras.`);

export const tickerLetters = z.string().regex(/^[A-Z]{4}$/, "A sigla tem 4 letras.");

/** Uma taxa em porcentagem, de 0 a 100. */
export const rateField = z.string().refine((field) => fieldToPoints(field) <= 100, "Escreva a taxa em porcentagem.");

/** A menor parte do caixa inicial, em porcentagem, com que cada negócio nasce. */
export const MINIMUM_CAPITAL_POINTS: Record<VentureKind, number> = { fund: 0, bank: 50, company: 50 };

/** Os pontos do controle deslizante na fração da API, com quatro casas ("0.3000"). */
export const pointsToShare = (points: number) => (points / 100).toFixed(4);

/**
 * Se o rascunho difere do que está salvo: completo, vale o que iria para a API ("1,50" e "1,5" são a
 * mesma taxa); incompleto, o que está escrito nos campos.
 */
export function draftChanged<Form extends object>(
  draft: object,
  savedForm: Form,
  body: object | null,
  savedBody: object | null,
) {
  if (body) return JSON.stringify(body) !== JSON.stringify(savedBody);
  return Object.entries(savedForm).some(([field, value]) => (draft as Record<string, unknown>)[field] !== value);
}
