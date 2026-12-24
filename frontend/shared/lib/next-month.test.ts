import { describe, expect, it } from "vitest";
import { nextMonthStart } from "./next-month";

describe("nextMonthStart", () => {
  it("é o dia 1º do mês seguinte, virando o ano em dezembro", () => {
    expect(nextMonthStart("2021-10-14")).toBe("2021-11-01");
    expect(nextMonthStart("2021-12-01")).toBe("2022-01-01");
  });
});
