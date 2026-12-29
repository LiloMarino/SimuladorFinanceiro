import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayNumber } from "@/shared/lib/utils/display";

/** Pontos inteiros com a unidade: 1240 → "1.240 pts". */
export const displayPoints = (value: string | number) => `${displayNumber(value, 0)} pts`;

export const POLITICAL_CAPITAL: MetricInfo = {
  label: "Capital político",
  description: "Pontos que o partido soma a cada mês fechado",
  definition:
    "Por mês, 1 ponto por cadeira e, para o partido do presidente, a aprovação, com 15% dela para cada partido com ministério; no fim, 100 por promessa cumprida.",
  example: "Ex.: 28 cadeiras e aprovação 62 → 90 no mês.",
  reading: "O impeachment tira metade do que a presidência e o ministério renderam.",
  format: displayPoints,
  topic: "promises-capital",
};
