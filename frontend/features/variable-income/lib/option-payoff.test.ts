import { describe, expect, it } from "vitest";
import { outcomeName, payoffSeries, valueAt } from "./option-payoff";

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

describe("outcomeName", () => {
  it("diz a variação nas pontas e o nome do preço nos outros finais", () => {
    expect(outcomeName({ kind: "fall", change: "-0.2" })).toBe("cai 20%");
    expect(outcomeName({ kind: "rise", change: "0.2" })).toBe("sobe 20%");
    expect(outcomeName({ kind: "break_even", change: "0.128" })).toBe("no empate");
  });
});
