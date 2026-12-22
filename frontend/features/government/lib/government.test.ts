import { describe, expect, it } from "vitest";
import type { GovernmentMeasure } from "@/types";
import {
  approvalArrow,
  approvalTone,
  daysUntil,
  generalToday,
  impactSentence,
  isSectorBenefit,
  lowStreakLabel,
  nextStep,
  percentLabel,
  pointsToFraction,
  rateRange,
  rateToFraction,
  sectorEffect,
  sectorRateRange,
  sectorRateReading,
  sectorRateRequest,
  signedPoints,
  todayRatePoints,
} from "./government";

const measure = (partial: Partial<GovernmentMeasure>) =>
  ({
    id: 1,
    status: "QUEUED",
    vote_date: "2020-03-31",
    effective: null,
    chance: null,
    ...partial,
  }) as GovernmentMeasure;

describe("percentLabel", () => {
  it("escreve só as casas que fazem falta", () => {
    expect(percentLabel("0.225")).toBe("22,5%");
    expect(percentLabel("0.15")).toBe("15%");
  });
});

describe("signedPoints", () => {
  it("usa o menos tipográfico e o mais explícito", () => {
    expect(signedPoints(4)).toBe("+4");
    expect(signedPoints(-1)).toBe("−1");
    expect(signedPoints(0)).toBe("0");
  });
});

describe("rateToFraction", () => {
  it("converte o percentual digitado na fração da API", () => {
    expect(rateToFraction("22,5")).toBe("0.225");
    expect(rateToFraction("15")).toBe("0.15");
    expect(rateToFraction("")).toBeNull();
  });
});

describe("generalToday", () => {
  it("mostra a tabela da renda fixa do topo ao piso", () => {
    expect(generalToday("FIXED_INCOME_TABLE", "0.15", "0.225")).toBe("22,5% → 15%");
  });

  it("mostra a tabela única como uma alíquota só", () => {
    expect(generalToday("FIXED_INCOME_TABLE", "0.15", "0.15")).toBe("15%");
  });

  it("chama de isentas as LCI e LCA sem imposto", () => {
    expect(generalToday("LCI_LCA_RATE", "0", null)).toBe("Isentas");
  });
});

describe("daysUntil", () => {
  it("conta os dias corridos e não passa de zero", () => {
    // De 14 mar a 29 mai: 17 + 30 + 29 = 76 dias
    expect(daysUntil("2020-03-14", "2020-05-29")).toBe(76);
    expect(daysUntil("2020-06-01", "2020-05-29")).toBe(0);
  });
});

describe("nextStep", () => {
  it("diz quando o Congresso vota a medida na fila", () => {
    expect(nextStep(measure({}), "2020-03-14")).toBe("Congresso vota em 31 mar");
  });

  it("conta os dias que faltam para a medida aprovada valer", () => {
    expect(nextStep(measure({ status: "APPROVED", effective: "2020-05-29" }), "2020-03-14")).toBe(
      "Vale em 29 mai · faltam 76 dias",
    );
  });

  it("lembra o placar da votação que derrubou a medida", () => {
    const vote = {
      blocs: [],
      needed: 51,
      yes: 44,
      no: 57,
      defected: 2,
      low: null,
      high: null,
      guide: null,
      pass_chance: null,
    };
    expect(nextStep(measure({ status: "REJECTED", vote }), "2020-03-14")).toBe("Rejeitada por 57 a 44");
  });
});

describe("sectorEffect", () => {
  it("mostra a alíquota atual e a nova enquanto a medida espera", () => {
    const taxed = measure({ kind: "SECTOR_TAX", value: "0.05", effective: "2020-05-29" });
    expect(sectorEffect(taxed, "0.15", "2020-03-14")).toBe("15% → 20% em 29 mai");
  });

  it("mostra só a alíquota nova depois que vale", () => {
    const taxed = measure({ kind: "SECTOR_TAX", value: "0.05", effective: "2020-05-29" });
    expect(sectorEffect(taxed, "0.15", "2020-06-01")).toBe("IR 20%");
  });

  it("mostra a alíquota abaixo da geral e não passa de zero", () => {
    const below = measure({ kind: "SECTOR_TAX", value: "-0.05", effective: "2020-05-29" });
    expect(sectorEffect(below, "0.15", "2020-06-01")).toBe("IR 10%");
    const floor = measure({ kind: "SECTOR_TAX", value: "-0.3", effective: "2020-05-29" });
    expect(sectorEffect(floor, "0.15", "2020-06-01")).toBe("IR 0%");
  });

  it("escreve a isenção do setor", () => {
    expect(sectorEffect(measure({ kind: "SECTOR_EXEMPT" }), "0.15", "2020-03-14")).toBe("IR 0% (isento)");
  });
});

describe("aprovação", () => {
  it("fica crítica abaixo do piso e em atenção abaixo de 50", () => {
    expect(approvalTone({ value: 22, floor: 25 })).toBe("destructive");
    expect(approvalTone({ value: 40, floor: 25 })).toBe("warning");
    expect(approvalTone({ value: 56, floor: 25 })).toBe("success");
  });

  it("aponta a seta pela variação desde o mês anterior", () => {
    expect(approvalArrow({ value: 56, previous: 50 })).toBe("▲");
    expect(approvalArrow({ value: 40, previous: 50 })).toBe("▼");
    expect(approvalArrow({ value: 50, previous: 50 })).toBe("");
    expect(approvalArrow({ value: 50, previous: null })).toBe("");
  });

  it("conta os fechamentos abaixo do piso sobre o total do impeachment", () => {
    expect(lowStreakLabel({ low_streak: 1, floor: 25, impeachment_months: 6 })).toBe(
      "1 de 6 meses seguidos abaixo de 25%",
    );
    expect(lowStreakLabel({ low_streak: 5, floor: 25, impeachment_months: 6 })).toBe(
      "5 de 6 meses seguidos abaixo de 25%",
    );
  });
});

describe("impactSentence", () => {
  it("conta o quanto a medida soma ao alvo no singular e no plural", () => {
    expect(impactSentence({ impact: 2 })).toContain("Soma 2 pontos ao alvo da aprovação geral");
    expect(impactSentence({ impact: 1 })).toContain("Soma 1 ponto ao alvo");
  });

  it("conta o quanto a medida tira do alvo e que o efeito cai pela metade", () => {
    expect(impactSentence({ impact: -3 })).toContain("Tira 3 pontos do alvo da aprovação geral");
    expect(impactSentence({ impact: -3 })).toContain("cai pela metade a cada 6 meses");
  });

  it("diz que a medida não muda o alvo quando os grupos se compensam", () => {
    expect(impactSentence({ impact: 0 })).toContain("Não muda o alvo");
  });
});

describe("rateRange", () => {
  it("leva a barra de cada imposto do piso ao teto do servidor", () => {
    expect(rateRange({ floor: "0", limit: "0.40" })).toEqual({ min: 0, max: 40, step: 0.5 });
    expect(rateRange({ floor: "0", limit: "0.60" })).toEqual({ min: 0, max: 60, step: 0.5 });
    expect(rateRange({ floor: "0", limit: "1" })).toEqual({ min: 0, max: 100, step: 0.5 });
  });

  it("não desenha barra no imposto sem teto", () => {
    expect(rateRange({ floor: "0", limit: null })).toBeNull();
  });
});

describe("sectorRateRange", () => {
  it("vai de 0% (isento) à geral mais o teto de pontos do servidor", () => {
    expect(sectorRateRange(15, "0.2")).toEqual({ min: 0, max: 35, step: 0.5 });
    expect(sectorRateRange(22.5, "0.2")).toEqual({ min: 0, max: 42.5, step: 0.5 });
  });
});

describe("sectorRateRequest", () => {
  it("0% pede a isenção", () => {
    expect(sectorRateRequest(0, 15)).toEqual({ kind: "SECTOR_EXEMPT" });
  });

  it("abaixo da geral manda a distância negativa", () => {
    expect(sectorRateRequest(10, 15)).toEqual({ kind: "SECTOR_TAX", value: "-0.05" });
    expect(sectorRateRequest(12.5, 15)).toEqual({ kind: "SECTOR_TAX", value: "-0.025" });
  });

  it("igual à geral manda distância zero", () => {
    expect(sectorRateRequest(15, 15)).toEqual({ kind: "SECTOR_TAX", value: "0" });
  });

  it("acima da geral, até o teto, manda a distância positiva", () => {
    expect(sectorRateRequest(20, 15)).toEqual({ kind: "SECTOR_TAX", value: "0.05" });
    expect(sectorRateRequest(35, 15)).toEqual({ kind: "SECTOR_TAX", value: "0.2" });
  });
});

describe("sectorRateReading", () => {
  it("descreve cada faixa da régua", () => {
    expect(sectorRateReading(0, 15)).toContain("isento");
    expect(sectorRateReading(10, 15)).toBe("Benefício fiscal: o setor paga 10% e os demais, 15%.");
    expect(sectorRateReading(15, 15)).toContain("Igual à alíquota geral");
    expect(sectorRateReading(20, 15)).toBe("O setor paga 20%, 5 pontos acima da geral (15%).");
  });
});

describe("isSectorBenefit", () => {
  it("é benefício a isenção e a distância negativa", () => {
    expect(isSectorBenefit(measure({ kind: "SECTOR_EXEMPT" }))).toBe(true);
    expect(isSectorBenefit(measure({ kind: "SECTOR_TAX", value: "-0.05" }))).toBe(true);
    expect(isSectorBenefit(measure({ kind: "SECTOR_TAX", value: "0" }))).toBe(false);
    expect(isSectorBenefit(measure({ kind: "SECTOR_TAX", value: "0.05" }))).toBe(false);
  });
});

describe("todayRatePoints", () => {
  it("lê o valor de hoje em pontos e, na renda fixa, o topo da tabela", () => {
    expect(todayRatePoints({ kind: "CONSUMPTION_TAX_RATE", value: "0.225", top_value: null })).toBe(22.5);
    expect(todayRatePoints({ kind: "FIXED_INCOME_TABLE", value: "0.15", top_value: "0.225" })).toBe(22.5);
  });
});

describe("pointsToFraction", () => {
  it("devolve ao servidor a fração dos pontos da barra", () => {
    expect(pointsToFraction(12.5)).toBe("0.125");
    expect(pointsToFraction(0.1)).toBe("0.001");
    expect(pointsToFraction(20)).toBe("0.2");
  });
});
