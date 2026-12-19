import { describe, expect, it } from "vitest";
import { displayElapsed, displayRoundLeft, displayWins, displayYears, marginOfError } from "./futures";

describe("marginOfError", () => {
  it("segue 98 ÷ √N arredondado", () => {
    expect(marginOfError(20)).toBe(22);
    expect(marginOfError(50)).toBe(14);
    expect(marginOfError(100)).toBe(10);
  });

  it("não quebra com zero futuros", () => {
    expect(marginOfError(0)).toBe(0);
  });
});

describe("displayWins", () => {
  it("escreve as vitórias com o tamanho da amostra", () => {
    expect(displayWins(77, 100)).toBe("77 de 100 futuros (77%)");
    expect(displayWins(3, 3)).toBe("3 de 3 futuros (100%)");
  });
});

describe("displayYears", () => {
  it("usa o singular para um ano", () => {
    expect(displayYears(1)).toBe("1 ano");
    expect(displayYears(5)).toBe("5 anos");
  });
});

describe("displayElapsed e displayRoundLeft", () => {
  it("escreve segundos e minutos", () => {
    expect(displayElapsed(45)).toBe("45 s");
    expect(displayElapsed(720)).toBe("12 min");
    expect(displayRoundLeft(null)).toBe("calculando quanto falta");
    expect(displayRoundLeft(40)).toBe("faltam ~40 s");
  });
});
