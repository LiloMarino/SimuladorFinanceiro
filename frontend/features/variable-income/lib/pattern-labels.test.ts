import { describe, expect, it } from "vitest";
import { estimateLabelWidth, fibonacciBlocks, visibleLabelKeys, type LabelSlot } from "./pattern-labels";

const slot = (key: string, x: number, above = true, y = 100): LabelSlot => ({
  key,
  x,
  y,
  width: estimateLabelWidth("Martelo"),
  above,
});

describe("nomes dos padrões no gráfico", () => {
  it("mostra todos os nomes quando há espaço entre os marcadores", () => {
    expect(visibleLabelKeys([slot("a", 100), slot("b", 300)])).toEqual(new Set(["a", "b"]));
  });

  it("esconde o nome que passa da borda da área do gráfico", () => {
    const keys = visibleLabelKeys([slot("esquerda", 10), slot("meio", 200), slot("direita", 395)], [], 400);
    expect(keys).toEqual(new Set(["meio"]));
  });

  it("esconde o nome que bate no vizinho e fica com o mais recente", () => {
    expect(visibleLabelKeys([slot("antigo", 100), slot("novo", 145, true, 90)])).toEqual(new Set(["novo"]));
  });

  it("nomes de lados opostos da vela não disputam o mesmo espaço", () => {
    expect(visibleLabelKeys([slot("alta", 100, false), slot("baixa", 100, true)])).toEqual(new Set(["alta", "baixa"]));
  });

  it("o nome some quando cai sobre a seta de outro padrão", () => {
    expect(visibleLabelKeys([slot("vizinho", 100, true, 100), slot("novo", 130, true, 120)])).toEqual(
      new Set(["vizinho"]),
    );
  });

  it("nomes em alturas bem diferentes convivem", () => {
    expect(visibleLabelKeys([slot("a", 100, true, 100), slot("b", 100, true, 200)])).toEqual(new Set(["a", "b"]));
  });

  it("um bloco já ocupado tira o nome que cai em cima dele", () => {
    const block = { left: 80, top: 68, width: 60, height: 14 };
    expect(visibleLabelKeys([slot("a", 100)], [block])).toEqual(new Set());
  });

  it("o Fibonacci ocupa uma faixa por nível, colada à esquerda", () => {
    const blocks = fibonacciBlocks([[200, 100]]);
    expect(blocks).toHaveLength(7);
    expect(blocks.every((block) => block.left === 6)).toBe(true);
    // nível 0 é a altura do segundo ponto; nível 1, a do primeiro
    expect(blocks.map((block) => block.top + 14)).toContain(200);
    expect(blocks.map((block) => block.top + 14)).toContain(100);
  });
});
