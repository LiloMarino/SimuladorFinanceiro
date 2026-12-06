import { describe, expect, it } from "vitest";
import { MAGNET_KEY, TOOL_GROUPS, toolOfKey } from "./chart-drawing-tools";

describe("ferramentas de desenho", () => {
  it("Desenhar traz as seis ferramentas e Medir a régua, cada uma com a sua tecla", () => {
    expect(TOOL_GROUPS.map((group) => [group.title, group.tools.map((tool) => `${tool.label} ${tool.key}`)])).toEqual([
      ["Desenhar", ["Tendência T", "Horizontal H", "Canal C", "Retângulo R", "Fibonacci F", "Texto A"]],
      ["Medir", ["Régua M"]],
    ]);
  });

  it("nenhuma tecla se repete, nem com a do ímã", () => {
    const keys = [...TOOL_GROUPS.flatMap((group) => group.tools.map((tool) => tool.key)), MAGNET_KEY];
    expect(new Set(keys).size).toBe(keys.length);
  });

  it("a tecla arma a ferramenta em maiúscula ou minúscula", () => {
    expect(toolOfKey("t")?.kind).toBe("trend");
    expect(toolOfKey("M")?.kind).toBe("ruler");
  });

  it("a tecla do ímã e as demais não armam ferramenta", () => {
    expect(toolOfKey(MAGNET_KEY)).toBeUndefined();
    expect(toolOfKey("Z")).toBeUndefined();
  });
});
