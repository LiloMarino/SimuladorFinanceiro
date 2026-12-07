import { describe, expect, it } from "vitest";
import type { StatementRow } from "@/types";
import { dayLabel, groupByDay } from "./statement-days";

const line = (id: number, date: string) => ({ id, date }) as StatementRow;

describe("groupByDay", () => {
  it("abre um grupo a cada data e mantém a ordem das linhas", () => {
    const days = groupByDay([line(5, "2026-03-15"), line(4, "2026-03-15"), line(3, "2026-03-14")]);
    expect(days.map((day) => [day.date, day.rows.map((row) => row.id)])).toEqual([
      ["2026-03-15", [5, 4]],
      ["2026-03-14", [3]],
    ]);
  });

  it("junta a mesma data numa faixa só, mesmo com linhas de outra data no meio", () => {
    const days = groupByDay([line(5, "2026-03-15"), line(4, "2026-03-14"), line(3, "2026-03-15")]);
    expect(days.map((day) => [day.date, day.rows.map((row) => row.id)])).toEqual([
      ["2026-03-15", [5, 3]],
      ["2026-03-14", [4]],
    ]);
  });

  it("devolve vazio sem linhas", () => {
    expect(groupByDay([])).toEqual([]);
  });
});

describe("dayLabel", () => {
  it("escreve a data e o dia da semana", () => {
    expect(dayLabel("2026-03-15")).toBe("15/03/2026 · domingo");
    expect(dayLabel("2026-03-14")).toBe("14/03/2026 · sábado");
  });
});
