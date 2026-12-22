import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { RangeSlider, Slider } from "./slider";

const render = (marker?: { value: number; label: string }) =>
  renderToStaticMarkup(
    <Slider
      aria-label="Alíquota"
      min={0}
      max={40}
      step={0.5}
      value={10}
      onValueChange={() => {}}
      {...(marker && { marker })}
    />,
  );

describe("Slider", () => {
  it("marca o valor de hoje na posição dele entre o mínimo e o máximo", () => {
    const html = render({ value: 10, label: "Hoje 10%" });
    expect(html).toContain('aria-label="Hoje 10%"');
    expect(html).toContain("left:25%");
  });

  it("não desenha marca sem o marcador", () => {
    expect(render()).not.toContain('data-slot="slider-marker"');
  });
});

const renderRange = (variant: "default" | "highlight") =>
  renderToStaticMarkup(
    <RangeSlider
      variant={variant}
      min={0}
      max={25}
      step={0.5}
      value={[5, 15]}
      thumbLabels={["Nota mínima", "Nota máxima"]}
      onValueChange={() => {}}
      onBarDrag={() => {}}
      segments={[
        { from: 0, to: 10, className: "bg-success/25", activeClassName: "bg-success" },
        { from: 10, to: 25, className: "bg-danger/25", activeClassName: "bg-danger" },
      ]}
    />,
  );

describe("RangeSlider", () => {
  it("no destaque a barra entre as alças não tem contorno nem preenchimento, mas segue arrastável", () => {
    const html = renderRange("highlight");
    const bar = html.match(/<div[^>]*data-slot="range-slider-bar"[^>]*>/)?.[0] ?? "";

    expect(bar).toContain("cursor-grab");
    expect(bar).not.toContain("border-2");
    expect(bar).not.toContain("bg-primary");
  });

  it("no destaque o trecho escolhido das faixas fica vivo e o resto esmaecido", () => {
    const html = renderRange("highlight");

    expect(html).toContain("bg-success/25");
    expect(html).toContain("bg-success");
    expect(html).toContain("left:20%;width:20%");
  });

  it("no destaque as alças usam a cor do texto", () => {
    expect(renderRange("highlight")).toContain("border-foreground");
    expect(renderRange("default")).not.toContain("border-foreground");
  });
});
