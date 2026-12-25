import { describe, expect, it } from "vitest";
import { SETTLEMENT_BARS, settlementBars } from "./settlement-bars";

const settlement = (day: number, value: string) => ({ session: `2021-01-${String(day).padStart(2, "0")}`, value });

describe("barras do acerto diário", () => {
  it("o tamanho é a fração do maior acerto, ganho ou perda", () => {
    const bars = settlementBars([settlement(4, "210"), settlement(5, "-420"), settlement(6, "0")]);

    expect(bars.map((bar) => bar.size)).toEqual([0.5, 1, 0]);
  });

  it("mostra só os pregões mais recentes", () => {
    const bars = settlementBars(Array.from({ length: SETTLEMENT_BARS + 3 }, (_, index) => settlement(index + 1, "1")));

    expect(bars).toHaveLength(SETTLEMENT_BARS);
    expect(bars[0]?.session).toBe("2021-01-04");
  });
});
