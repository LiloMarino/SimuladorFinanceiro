import { describe, expect, it } from "vitest";
import { outcomeAt, outcomeName, payoffSeries, snapToOutcome, startingPrice, valueAt } from "./option-payoff";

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

describe("final apontado", () => {
  const outcome = (kind: "fall" | "today" | "break_even" | "rise", price: string, change: string, result: string) => ({
    kind,
    price,
    change,
    result,
    option: "0",
    premium: "-530",
    shares: null,
  });
  const payoff = {
    outcomes: [
      outcome("fall", "24", "-0.2", "-530"),
      outcome("today", "30", "0", "-530"),
      outcome("break_even", "32.56", "0.0853", "0"),
      outcome("rise", "36", "0.2", "1720"),
    ],
    line: points(["24", "-530"], ["31.5", "-530"], ["32.56", "0"], ["36", "1720"]),
    max_loss: "530",
    break_even: "32.56",
  };

  it("começa na ponta em que a opção tem valor", () => {
    expect(startingPrice(payoff, "CALL")).toBe(36);
    expect(startingPrice(payoff, "PUT")).toBe(24);
  });

  it("gruda no final mais próximo e fica dentro da faixa de preços", () => {
    expect(snapToOutcome(payoff, 32.5)).toBe(32.56);
    expect(snapToOutcome(payoff, 34.128)).toBe(34.13);
    expect(snapToOutcome(payoff, 50)).toBe(36);
    expect(snapToOutcome(payoff, 3)).toBe(24);
  });

  it("dá o resultado e o nome do final, da tabela ou de um preço qualquer", () => {
    expect(outcomeAt(payoff, "30", 32.56)).toEqual({ price: 32.56, result: 0, name: "no empate" });
    expect(outcomeAt(payoff, "30", 34.56)).toMatchObject({ result: 1000, name: "sobe 15%" });
    expect(outcomeAt(payoff, "30", 27)).toMatchObject({ result: -530, name: "cai 10%" });
  });
});
