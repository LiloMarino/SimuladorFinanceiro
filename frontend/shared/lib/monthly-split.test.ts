import { describe, expect, it } from "vitest";
import { monthlySlots } from "./monthly-split";

describe("monthlySlots", () => {
  const slots = monthlySlots(2022, [
    { month: "2022-02-01", total: 0.25, part: 0.1 },
    { month: "2022-03-01", total: -0.04, part: 0 },
  ]);

  it("tem os doze meses do ano, com o mês sem dado vazio", () => {
    expect(slots).toHaveLength(12);
    expect(slots[0]).toMatchObject({ month: "2022-01-01", total: null, stackedPart: null, stackedLoss: null });
    expect(slots[11]?.month).toBe("2022-12-01");
  });

  it("divide o total entre a parte e o resto", () => {
    expect(slots[1]?.stackedPart).toBe(0.1);
    expect(slots[1]?.stackedRest).toBeCloseTo(0.15);
    expect(slots[1]?.stackedLoss).toBeNull();
  });

  it("o total negativo vira um trecho só", () => {
    expect(slots[2]).toMatchObject({ stackedPart: null, stackedRest: null, stackedLoss: -0.04 });
  });
});
