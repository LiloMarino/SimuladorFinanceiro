import { describe, expect, it } from "vitest";
import { assetRateLabel } from "./fixed-income-rate";

describe("a rentabilidade do título", () => {
  it("a debênture paga o índice mais o adicional", () => {
    expect(assetRateLabel({ investment_type: "Debênture", rate_index: "CDI", interest_rate: "0.015" })).toBe(
      "CDI + 1,5%",
    );
    expect(
      assetRateLabel({ investment_type: "Debênture incentivada", rate_index: "IPCA", interest_rate: "0.0634" }),
    ).toBe("IPCA + 6,34%");
  });

  it("o CDB paga uma parte do índice", () => {
    expect(assetRateLabel({ investment_type: "CDB", rate_index: "CDI", interest_rate: "1.1" })).toBe("110,00% do CDI");
  });
});
