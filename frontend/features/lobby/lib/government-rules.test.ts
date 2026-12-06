import { describe, expect, it } from "vitest";
import {
  affiliationDeadline,
  campaignOpening,
  defaultFirstElection,
  difficultyExample,
  fitFirstElection,
  governmentRuleError,
  initialAccountDescription,
  initialAccountExample,
  moveFirstElection,
  spansYears,
  wholeYears,
} from "./government-rules";

describe("spansYears", () => {
  it("conta o fim como alcançando o início mais N anos", () => {
    expect(spansYears("2020-01-01", "2025-01-01", 5)).toBe(true);
    expect(spansYears("2020-01-01", "2024-12-31", 5)).toBe(false);
  });

  it("recusa data incompleta", () => {
    expect(spansYears("2020-01-01", "01/2030", 5)).toBe(false);
  });
});

describe("wholeYears", () => {
  it("devolve os anos cheios da partida", () => {
    expect(wholeYears("2010-01-01", "2013-06-30")).toBe(3);
    expect(wholeYears("2010-01-01", "2030-12-31")).toBe(20);
  });
});

describe("defaultFirstElection", () => {
  it("cai em 7 de outubro do ano seguinte ao início", () => {
    expect(defaultFirstElection("2010-01-01", "2030-12-31")).toBe("2011-10-07");
  });

  it("não passa do fim da partida", () => {
    expect(defaultFirstElection("2010-01-01", "2011-06-30")).toBe("2011-06-30");
  });
});

describe("fitFirstElection", () => {
  it.each([
    // Início antes do domingo de outubro do ano eleitoral
    ["2001-01-01", "2006-12-31", "2000-10-08", "2002-10-06"],
    // Início depois desse domingo: vale o do ano eleitoral seguinte
    ["2002-10-10", "2012-12-31", "2001-01-01", "2006-10-01"],
    // A eleição precisa vir depois do início, não no próprio dia
    ["2002-10-06", "2012-12-31", "2001-01-01", "2006-10-01"],
    // O fim alcança o domingo do ano eleitoral
    ["2003-01-01", "2006-10-01", "2010-01-01", "2006-10-01"],
    // Data dentro da janela fica como está
    ["2010-01-01", "2030-12-31", "2011-10-07", "2011-10-07"],
    // Fim antes do domingo do ano eleitoral: nada a ajustar
    ["2003-01-01", "2006-09-30", "2010-01-01", "2010-01-01"],
    // Sem ano eleitoral dentro da partida
    ["2003-01-01", "2005-12-31", "2010-01-01", "2010-01-01"],
    // Data em digitação fica para a máscara
    ["2003-01-01", "2012-12-31", "10/2", "10/2"],
  ])("início %s, fim %s, eleição %s -> %s", (start, end, firstElection, expected) => {
    expect(fitFirstElection(start, end, firstElection)).toBe(expected);
  });
});

describe("moveFirstElection", () => {
  it("devolve a data nova e o aviso com a data em dd/MM/aaaa", () => {
    expect(moveFirstElection({ start: "2001-01-01", end: "2006-12-31", firstElection: "2000-10-08" })).toEqual({
      firstElection: "2002-10-06",
      notice: "A eleição foi para 06/10/2002, a primeira dentro da partida",
    });
  });

  it("não devolve nada quando a eleição continua dentro da partida", () => {
    expect(moveFirstElection({ start: "2010-01-01", end: "2030-12-31", firstElection: "2011-10-07" })).toBeNull();
  });
});

describe("campaignOpening", () => {
  it("abre um ano antes da eleição", () => {
    expect(campaignOpening("2010-01-01", "2011-10-07")).toBe("2010-10-07");
  });

  it("não abre antes do início da partida", () => {
    expect(campaignOpening("2010-06-01", "2011-03-01")).toBe("2010-06-01");
  });
});

describe("affiliationDeadline", () => {
  it("fecha 6 meses antes do 1º turno", () => {
    expect(affiliationDeadline("2017-01-01", "2018-10-07")).toBe("2018-04-07");
  });

  it("nunca fecha antes do início da partida", () => {
    expect(affiliationDeadline("2018-06-01", "2018-10-07")).toBe("2018-06-01");
  });
});

describe("governmentRuleError", () => {
  const ok = { start: "2010-01-01", end: "2030-12-31", firstElection: "2011-10-07" };

  it("aceita as datas certas", () => {
    expect(governmentRuleError(ok)).toBeNull();
  });

  it("pede 5 anos de partida", () => {
    expect(governmentRuleError({ ...ok, end: "2013-06-30" })?.path).toBe("endDate");
  });

  it("exige a primeira eleição dentro da partida", () => {
    expect(governmentRuleError({ ...ok, firstElection: "2010-01-01" })?.path).toBe("firstElection");
    expect(governmentRuleError({ ...ok, firstElection: "2031-01-01" })?.path).toBe("firstElection");
    expect(governmentRuleError({ ...ok, firstElection: "" })?.message).toBe("Escolha a data da primeira eleição.");
  });
});

describe("difficultyExample", () => {
  it("mostra a verba do computador sobre um fundo de R$ 8.000", () => {
    expect(difficultyExample("EASY")).toContain("R$ 4.000");
    expect(difficultyExample("NORMAL")).toContain("R$ 8.000 por mês");
    expect(difficultyExample("HARD")).toContain("R$ 12.000");
  });
});

describe("initialAccountExample", () => {
  const preview = {
    year: 2017,
    playable: { debt: "0.6984", primary: "0", primary_amount: "0", premium: "0.0097" },
    realistic: { debt: "0.6984", primary: "-0.017", primary_amount: "-110000000000", premium: "0.0097" },
  };

  it("na conta jogável o resultado primário é zero e não traz valor em reais", () => {
    const example = initialAccountExample("PLAYABLE", preview);

    expect(example.figures).toEqual(["dívida 69,8% do PIB", "resultado primário zero"]);
    expect(example.premium).toContain("0,97 ponto");
  });

  it("na conta realista mostra o déficit em % do PIB e em reais", () => {
    const example = initialAccountExample("REALISTIC", preview);

    expect(example.figures[1]).toBe("déficit primário de 1,7% do PIB por ano (R$ 110 bi)");
  });

  it("sem prêmio, explica que a dívida está abaixo da faixa", () => {
    const calm = { ...preview, playable: { ...preview.playable, premium: "0" } };

    expect(initialAccountExample("PLAYABLE", calm).premium).toContain("abaixo de 50% do PIB");
  });
});

describe("initialAccountDescription", () => {
  const preview = {
    year: 2017,
    playable: { debt: "0.6984", primary: "0", primary_amount: "0", premium: "0.0097" },
    realistic: { debt: "0.6984", primary: "-0.017", primary_amount: "-110000000000", premium: "0.0097" },
  };

  it("a realista cita o ano e o déficit herdados", () => {
    expect(initialAccountDescription("REALISTIC", preview)).toContain("conta real de 2017");
    expect(initialAccountDescription("REALISTIC", preview)).toContain("déficit primário de 1,7%");
  });

  it("sem os dados do servidor, a realista fica genérica", () => {
    expect(initialAccountDescription("REALISTIC", undefined)).toContain("reais do ano anterior");
  });
});
