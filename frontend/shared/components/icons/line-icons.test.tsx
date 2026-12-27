import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import * as lineIcons from "./line-icons";

describe("ícones de traço próprios", () => {
  it.each(Object.entries(lineIcons))("%s é um svg na cor do texto, no tamanho e na classe pedidos", (_name, Icon) => {
    const html = renderToStaticMarkup(<Icon size={96} className="text-primary" />);
    expect(html).toMatch(/^<svg /);
    expect(html).toContain('stroke="currentColor"');
    expect(html).toContain('width="96"');
    expect(html).toContain('height="96"');
    expect(html).toContain("text-primary");
  });
});
