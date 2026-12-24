import type { SeriesCoverage } from "@/types";

// Indexadores da renda fixa: a partida só nasce com os três cobertos no início
const RATE_SERIES = ["CDI", "SELIC", "IPCA"];

/** O último dia em que a série tem preço, real ou do futuro gerado; nulo na série sem dado. */
export function seriesEnd({ real_end, generated_end }: SeriesCoverage): string | null {
  return generated_end && (!real_end || generated_end > real_end) ? generated_end : real_end;
}

export type CoverageCheck = {
  /** Indexadores sem dado no dia de início: bloqueiam a partida */
  missingAtStart: SeriesCoverage[];
  /** Séries do mercado cujo dado, real ou gerado, acaba antes da data final: dali em diante vale o último valor */
  endingBeforeEnd: SeriesCoverage[];
};

/** Datas em ISO ("2020-01-06") se comparam como texto. O IPCA é mensal e vale desde o dia 1. */
export function checkCoverage(coverage: SeriesCoverage[], startDate: string, endDate: string): CoverageCheck {
  const missingAtStart = coverage.filter((s) => {
    if (s.kind !== "INDICATOR" || !RATE_SERIES.includes(s.key)) return false;
    const reference = s.key === "IPCA" ? `${startDate.slice(0, 8)}01` : startDate;
    return !s.start || s.start > reference;
  });
  // O PIB e o desemprego seguem o modelo da partida depois do fim do dado real, e o Focus não entra na partida
  const endingBeforeEnd = coverage.filter((s) => {
    const end = seriesEnd(s);
    return s.kind !== "MACRO" && s.kind !== "EXPECTATION" && end !== null && end < endDate;
  });

  return { missingAtStart, endingBeforeEnd };
}
