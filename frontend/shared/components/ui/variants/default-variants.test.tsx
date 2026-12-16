import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { Alert } from "../alert";
import { Card } from "../card";
import { Input } from "../input";
import { buttonVariants } from "./buttonVariants";
import { toggleVariants } from "./toggleVariants";

describe("variantes de controle compacto do design system", () => {
  it("o botão sem props continua com 40 px e sem estilo de camada", () => {
    const classes = buttonVariants();
    expect(classes).toBe(buttonVariants({ variant: "default", size: "default" }));
    expect(classes).toContain("h-10");
    expect(classes).not.toContain("data-active");
  });

  it("o botão de camada e o tamanho field-sm só valem quando pedidos", () => {
    expect(buttonVariants({ size: "field-sm" })).toContain("h-8");
    expect(buttonVariants({ variant: "layer" })).toContain("data-active:bg-info-soft");
    expect(buttonVariants({ size: "field" })).toContain("h-10");
  });

  it("o item do grupo segmentado sem tamanho continua com 32 px", () => {
    const classes = toggleVariants();
    expect(classes).toBe(toggleVariants({ size: "default" }));
    expect(classes).toContain("h-8");
    expect(toggleVariants({ size: "strip" })).toContain("h-6.5");
  });

  it("o campo sem tamanho continua com 40 px", () => {
    const html = renderToStaticMarkup(<Input />);
    expect(html).toContain('data-size="default"');
    expect(html).toContain("h-10");
    expect(renderToStaticMarkup(<Input fieldSize="dense" />)).toContain('data-size="dense"');
  });

  it("o card sem variante continua com borda e cantos arredondados", () => {
    const html = renderToStaticMarkup(<Card />);
    expect(html).toContain('data-variant="default"');
    expect(renderToStaticMarkup(<Card variant="pane" />)).toContain('data-variant="pane"');
  });

  it("o alerta sem tamanho continua com o respiro padrão e o compacto só vale quando pedido", () => {
    const padrao = renderToStaticMarkup(<Alert />);
    expect(padrao).toContain("px-3.5");
    expect(padrao).toContain("py-2.5");
    const compacto = renderToStaticMarkup(<Alert size="sm" />);
    expect(compacto).toContain("py-1.5");
    expect(compacto).not.toContain("py-2.5");
  });

  it("o card tem as variantes suaves de ganho e de perda", () => {
    expect(renderToStaticMarkup(<Card variant="success-soft" />)).toContain('data-variant="success-soft"');
    expect(renderToStaticMarkup(<Card variant="destructive-soft" />)).toContain('data-variant="destructive-soft"');
  });
});
