import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { Slider } from "./slider";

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
