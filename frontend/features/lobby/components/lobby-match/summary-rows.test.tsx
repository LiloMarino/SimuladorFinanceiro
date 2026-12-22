import { describe, expect, it } from "vitest";
import { settings } from "../../lib/settings.fixture";
import { toFormValues } from "../../lib/simulation-form";
import { summaryRows } from "./summary-rows";

const labels = (data: typeof settings) => summaryRows(toFormValues(data), null).map((row) => row.label);

describe("resumo das regras do lobby", () => {
  it("com o governo ligado mostra a intensidade", () => {
    expect(labels({ ...settings, government_enabled: true, government_intensity: "EXAGGERATED" })).toContain(
      "Intensidade do governo",
    );
  });

  it("sem o governo a intensidade não aparece", () => {
    expect(labels({ ...settings, government_enabled: false })).not.toContain("Intensidade do governo");
  });
});
