import { describe, expect, it } from "vitest";
import { SCALE_DAYS, SCALE_LABELS, TIME_SCALES } from "./chart-config";

describe("períodos do gráfico", () => {
  it("vão de 1 mês a tudo, sem 1 semana", () => {
    expect(TIME_SCALES.map((scale) => SCALE_LABELS[scale])).toEqual(["1M", "3M", "1A", "3A", "5A", "Tudo"]);
    expect(Object.values(SCALE_LABELS)).not.toContain("1S");
  });

  it("cada período tem os dias que o rótulo diz", () => {
    expect(TIME_SCALES.map((scale) => SCALE_DAYS[scale])).toEqual([30, 90, 365, 3 * 365, 5 * 365, null]);
  });
});
