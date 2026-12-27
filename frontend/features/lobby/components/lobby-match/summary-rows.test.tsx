import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { settings } from "../../lib/settings.fixture";
import { toFormValues, toSettingsBody } from "../../lib/simulation-form";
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

  it("a Expansão Banco entra nas expansões só quando ligada, e vai no corpo das regras", () => {
    const expansions = (bank: boolean) => {
      const values = toFormValues({ ...settings, bank_enabled: bank });
      const row = summaryRows(values, null).find((r) => r.label === "Expansões");
      return { html: renderToStaticMarkup(<>{row?.value}</>), body: toSettingsBody(values).bank_enabled };
    };

    expect(expansions(true).html).toContain("Banco");
    expect(expansions(true).body).toBe(true);
    expect(expansions(false).html).not.toContain("Banco");
    expect(expansions(false).body).toBe(false);
  });
});
