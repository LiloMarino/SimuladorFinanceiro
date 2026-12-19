import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { StrategyInfo } from "@/types";
import { ParamPills } from "./param-pills";

const strategy = {
  key: "moving_average",
  params: [{ key: "short", label: "Média curta", kind: "int", default: 20, min: 5, max: 100, unit: "dias", hint: "" }],
} as unknown as StrategyInfo;

describe("ParamPills", () => {
  it("limita a etiqueta à largura do cartão e leva o texto inteiro no title", () => {
    const html = renderToStaticMarkup(<ParamPills strategy={strategy} values={{ short: 30 }} />);
    expect(html).toContain('title="Média curta 30 dias"');
    expect(html).toContain("max-w-full");
    expect(html).toContain("truncate");
  });
});
