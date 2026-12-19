import { describe, expect, it } from "vitest";
import { summaryWithLabel } from "./targets";

const element = (textContent: string, closest: unknown = null) => ({ textContent, closest: () => closest });

/** Raiz de mentira: devolve os `dt` do exemplo sem precisar de um DOM. */
const rootWith = (labels: unknown[]) => ({ querySelectorAll: () => labels }) as unknown as HTMLElement;

describe("summaryWithLabel", () => {
  it("devolve o bloco que contém o rótulo do total", () => {
    const block = element("Total estimado R$ 3.812,00 Caixa depois R$ 96.188,00");
    const root = rootWith([element("Preço"), element("Total estimado", block), element("Caixa depois", block)]);

    expect(summaryWithLabel("Total estimado")(root)).toBe(block);
  });

  it("aceita o rótulo com texto depois (nome do caixa)", () => {
    const block = element("bloco");
    const root = rootWith([element("Caixa livre depois", block)]);

    expect(summaryWithLabel("Caixa livre")(root)).toBe(block);
  });

  it("devolve nulo quando o rótulo não está em cena", () => {
    const root = rootWith([element("Preço", element("x"))]);

    expect(summaryWithLabel("Total estimado")(root)).toBeNull();
  });
});
