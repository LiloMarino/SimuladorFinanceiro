import { describe, expect, it } from "vitest";
import { lendingDescription } from "./lending-text";

describe("lendingDescription", () => {
  it("cita o ganho de empréstimo da sala", () => {
    expect(lendingDescription("0.0100")).toBe(
      "Rende 1% ao ano a cada pregão e os proventos chegam como sempre. Para vender, você pede a devolução, e as ações voltam no pregão seguinte.",
    );
  });

  it("acompanha a taxa escolhida no lobby, com casas quando ela tem", () => {
    expect(lendingDescription("0.0025")).toContain("Rende 0,25% ao ano");
    expect(lendingDescription("0.03")).toContain("Rende 3% ao ano");
  });
});
