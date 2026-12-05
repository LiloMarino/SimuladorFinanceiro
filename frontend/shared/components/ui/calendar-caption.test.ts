import { describe, expect, it } from "vitest";
import { clampMonth, monthChoices, monthName, yearChoices } from "./calendar-caption";

const start = new Date(1993, 2);
const end = new Date(2040, 8);

describe("monthChoices", () => {
  it("lista os doze meses em português nos anos do meio", () => {
    const months = monthChoices(2020, start, end);
    expect(months).toHaveLength(12);
    expect(months[0]).toEqual({ value: "0", label: "Janeiro" });
    expect(months[11]).toEqual({ value: "11", label: "Dezembro" });
  });

  it("corta os meses fora dos limites no primeiro e no último ano", () => {
    expect(monthChoices(1993, start, end)[0]?.label).toBe("Março");
    expect(monthChoices(2040, start, end).at(-1)?.label).toBe("Setembro");
  });
});

describe("yearChoices", () => {
  it("vai do primeiro ao último ano, inclusive", () => {
    const years = yearChoices(start, end);
    expect(years[0]?.value).toBe("1993");
    expect(years.at(-1)?.value).toBe("2040");
    expect(years).toHaveLength(48);
  });
});

describe("clampMonth", () => {
  it("mantém o mês dentro dos limites", () => {
    expect(clampMonth(new Date(2020, 5, 15), start, end)).toEqual(new Date(2020, 5));
  });

  it("puxa para o limite quando o ano escolhido cai fora", () => {
    expect(clampMonth(new Date(1993, 0), start, end)).toEqual(new Date(1993, 2));
    expect(clampMonth(new Date(2040, 11), start, end)).toEqual(new Date(2040, 8));
  });
});

describe("monthName", () => {
  it("devolve o nome do mês com a primeira letra maiúscula", () => {
    expect(monthName(4)).toBe("Maio");
  });
});
