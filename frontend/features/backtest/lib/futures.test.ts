import { describe, expect, it } from "vitest";
import {
  displayElapsed,
  displayMemory,
  displayProcesses,
  displayRoundLeft,
  displayWins,
  displayYears,
  estimateMemoryMb,
  marginOfError,
  roundProcesses,
} from "./futures";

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

describe("estimateMemoryMb", () => {
  const model = {
    process_memory_base_mb: 345,
    process_memory_per_year_mb: 9.7,
    process_memory_per_strategy_year_mb: 1.18,
  };

  // Pico de um processo medido jogando futuros de verdade: [estratégias, anos, MB]
  const measured = [
    [1, 5, 382.7],
    [1, 20, 556.5],
    [6, 5, 427.7],
    [6, 20, 704.4],
  ] as const;

  it("fica a menos de 25% do pico medido em 5 e 20 anos, com 1 e 6 estratégias", () => {
    for (const [strategies, years, peak] of measured) {
      const estimate = estimateMemoryMb(model, 1, years, strategies);
      expect(Math.abs(estimate / peak - 1)).toBeLessThan(0.25);
    }
  });

  it("multiplica pelo número de processos", () => {
    expect(estimateMemoryMb(model, 6, 5, 6)).toBeCloseTo(6 * estimateMemoryMb(model, 1, 5, 6));
  });
});

describe("roundProcesses", () => {
  it("usa o automático sem escolha e nunca passa de um por futuro", () => {
    expect(roundProcesses({ auto_processes: 6 }, null, 50)).toBe(6);
    expect(roundProcesses({ auto_processes: 6 }, 12, 50)).toBe(12);
    expect(roundProcesses({ auto_processes: 6 }, 24, 10)).toBe(10);
  });
});

describe("displayMemory e displayProcesses", () => {
  it("escreve a memória em MB ou GB, com vírgula decimal", () => {
    expect(displayMemory(640)).toBe("640 MB");
    expect(displayMemory(2458)).toBe("2,4 GB");
    expect(displayMemory(16200)).toBe("15,8 GB");
  });

  it("usa o singular para um processo", () => {
    expect(displayProcesses(1)).toBe("1 processo");
    expect(displayProcesses(6)).toBe("6 processos");
  });
});
