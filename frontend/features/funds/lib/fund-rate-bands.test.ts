import { describe, expect, it } from "vitest";
import { rateBands } from "./fund-rate-bands";

const month = (number: number, rate: string) => ({
  month: `2022-${String(number).padStart(2, "0")}-01`,
  profit: "0",
  paid: "0",
  rate,
  profit_per_quota: "0",
  paid_per_quota: "0",
  cash_short: false,
});

describe("rateBands", () => {
  it("junta os meses seguidos com a mesma parte e abre um trecho na mudança", () => {
    const bands = rateBands([
      month(2, "0.8"),
      month(3, "0.8"),
      month(4, "0.95"),
      month(5, "0.95"),
      month(6, "0.95"),
      month(7, "0.95"),
    ]);

    expect(bands.map(({ start, length }) => [start, length])).toEqual([
      [1, 2],
      [3, 4],
    ]);
    expect(bands[0]?.text).toBe("80% do lucro");
    expect(bands[1]?.text).toBe("95% do lucro vira rendimento");
  });
});
