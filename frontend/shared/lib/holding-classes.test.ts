import { describe, expect, it } from "vitest";
import { compositionOf } from "./holding-classes";

const position = (asset_class: "cash" | "stocks", value: string, fraction: string) => ({
  ticker: null,
  name: "Posição",
  asset_class,
  quantity: null,
  value,
  fraction,
});

describe("compositionOf", () => {
  it("soma o valor e a fatia das posições de cada classe", () => {
    const composition = compositionOf([
      position("cash", "100", "0.25"),
      position("stocks", "200", "0.5"),
      position("stocks", "100", "0.25"),
    ]);

    expect(composition).toEqual([
      { asset_class: "cash", value: "100", fraction: "0.25" },
      { asset_class: "stocks", value: "300", fraction: "0.75" },
    ]);
  });
});
