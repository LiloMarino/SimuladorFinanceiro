import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { Checkbox } from "@/shared/components/ui/checkbox";
import { Switch } from "@/shared/components/ui/switch";
import { byId, summaryWithLabel } from "./targets";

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

describe("byId", () => {
  type Fake = { getAttribute: () => string | null; matches: () => boolean; previousElementSibling: Fake | null };

  const fake = (hidden: boolean, control: boolean, previous: Fake | null = null): Fake => ({
    getAttribute: () => (hidden ? "true" : null),
    matches: () => control,
    previousElementSibling: previous,
  });
  const find = (element: Fake | null) => byId("x")({ querySelector: () => element } as unknown as HTMLElement);

  it("devolve o próprio elemento quando ele se vê", () => {
    const field = fake(false, false);

    expect(find(field)).toBe(field);
  });

  it("troca o campo escondido da chave pelo controle que se vê", () => {
    const control = fake(false, true);
    const input = fake(true, false, fake(false, false, control));

    expect(find(input)).toBe(control);
  });

  it("devolve nulo quando o id não está em cena", () => {
    expect(find(null)).toBeNull();
  });

  it.each([
    ["switch", Switch],
    ["checkbox", Checkbox],
  ])("conta com o id num campo escondido logo depois do controle (%s)", (role, Control) => {
    const html = renderToStaticMarkup(createElement(Control, { id: "order-margin" }));

    expect(html).toMatch(new RegExp(`role="${role}".*</span><input[^>]*id="order-margin"[^>]*aria-hidden="true"`));
  });
});
