import { describe, expect, it } from "vitest";
import { payoffSeries, valueAt } from "./option-payoff";

const points = (...pairs: [string, string][]) => pairs.map(([price, result]) => ({ price, result }));

describe("payoffSeries", () => {
  const line = points(["24", "-976"], ["28.5", "-976"], ["30.94", "0"], ["36", "2024"]);

  it("separa o ganho da perda", () => {
    expect(payoffSeries(line, null).map(({ gain, loss }) => [gain, loss])).toEqual([
      [0, -976],
      [0, -976],
      [0, 0],
      [2024, 0],
    ]);
  });

  it("lê o resultado só das ações nos preços da linha principal", () => {
    const series = payoffSeries(line, points(["24", "-2400"], ["36", "2400"]));

    expect(series.map((point) => Math.round(point.shares ?? 0))).toEqual([-2400, -600, 376, 2400]);
  });
});

describe("valueAt", () => {
  it("segue a última inclinação num preço além da linha", () => {
    const line = points(["24", "505"], ["31.5", "505"], ["36", "-1745"]);

    expect(valueAt(line, 45)).toBe(-6245);
  });
});
