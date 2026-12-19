import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import { DEFAULT_DRAW, drawProblem, type PresetDraw } from "@/shared/lib/strategy-presets";
import type { StrategyInfo } from "@/types";
import { PresetDrawField } from "./preset-draw-field";

const strategies = [
  {
    key: "hold",
    name: "Comprar e segurar",
    params: [],
    presets: [
      {
        key: "hold.best",
        name: "Melhor nos testes",
        level: "very_hard",
        score: 18,
        score_low: 15,
        score_high: 21,
        params: {},
      },
      { key: "hold.default", name: "Padrão", level: "easy", score: 8, score_low: 5, score_high: 11, params: {} },
    ],
  },
] as unknown as StrategyInfo[];

function render(draw: PresetDraw) {
  return renderToStaticMarkup(
    <PresetDrawField draw={draw} strategies={strategies} problem={drawProblem(draw, strategies)} onChange={vi.fn()} />,
  );
}

describe("PresetDrawField", () => {
  it("sem configuração na faixa, cita a de nota mais alta", () => {
    const html = render({ ...DEFAULT_DRAW, by: "score", min: 20, max: 25 });

    expect(html).toContain(
      "Nenhuma configuração tem nota entre 20,0 e 25,0. A mais alta é Comprar e segurar · Melhor nos testes, com 18,0.",
    );
  });

  it("com configuração na faixa, conta quantas cabem", () => {
    const html = render({ ...DEFAULT_DRAW, by: "score", min: 13, max: 20 });

    expect(html).toContain("1 configuração nessa faixa");
  });

  it("pela nota, mostra os cortes da escala e um ponto por configuração", () => {
    const html = render({ ...DEFAULT_DRAW, by: "score", min: 13, max: 20 });

    for (const cut of ["0", "10", "13", "16", "20", "25"]) expect(html).toContain(`>${cut}</span>`);
    expect(html.match(/title="Comprar e segurar · /g)).toHaveLength(2);
  });

  it("pelo nível, o nível sem configuração fica desabilitado", () => {
    const html = render(DEFAULT_DRAW);

    expect(html).toMatch(/<button[^>]*aria-disabled="true"[^>]*>(?:(?!<\/button>).)*Lendário/);
  });
});
