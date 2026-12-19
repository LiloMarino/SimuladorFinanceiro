import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import type { StrategyInfo } from "@/types";
import { PresetPicker } from "./preset-picker";

type Preset = StrategyInfo["presets"][number];

const preset = (key: string, name: string, level: Preset["level"], score: number): Preset => ({
  key,
  name,
  level,
  score,
  score_low: score - 3,
  score_high: score + 2.5,
  params: {},
});

const best = preset("best", "Melhor nos testes", "very_hard", 17.64);
const presets = [preset("default", "Padrão", "easy", 8), best, preset("calm", "Calma", "very_hard", 16.2)];

function render(selected: Preset | undefined) {
  return renderToStaticMarkup(<PresetPicker presets={presets} selected={selected} onSelect={vi.fn()} />);
}

/** O botão do segmento de um nível, do começo da tag até o rótulo dele. */
function segment(html: string, label: string) {
  const match = html.match(new RegExp(`<button[^>]*>(?:(?!</button>).)*?${label}(?:(?!</button>).)*</button>`));
  return match?.[0] ?? "";
}

describe("PresetPicker", () => {
  it("o nível sem configuração fica desabilitado e o com configuração, não", () => {
    const html = render(best);

    expect(segment(html, "Lendário")).toContain(`aria-disabled="true"`);
    expect(segment(html, "Muito difícil")).not.toContain(`aria-disabled="true"`);
  });

  it("cada segmento diz quantas configurações o nível tem", () => {
    const html = render(best);

    expect(segment(html, "Muito difícil")).toContain(">2<");
    expect(segment(html, "Fácil")).toContain(">1<");
    expect(segment(html, "Lendário")).toContain(">0<");
  });

  it("marca o nível da configuração escolhida e lista as do nível, da maior nota para a menor", () => {
    const html = render(best);

    expect(segment(html, "Muito difícil")).toContain('aria-pressed="true"');
    expect(html.indexOf("Melhor nos testes")).toBeLessThan(html.indexOf("Calma"));
    expect(html).not.toContain("Padrão");
  });

  it("cada cartão traz a nota e a faixa com uma casa decimal", () => {
    const html = render(best);

    expect(html).toContain("Nota 17,6");
    expect(html).toContain("entre 14,6 e 20,1");
  });

  it("com parâmetros fora de todas as configurações, mostra Personalizado e nenhum segmento marcado", () => {
    const html = render(undefined);

    expect(html).toContain("Personalizado");
    expect(html).not.toContain('aria-pressed="true"');
  });
});
