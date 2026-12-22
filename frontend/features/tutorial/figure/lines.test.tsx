import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { Figure } from "./figure";

const chart = (
  <Figure.Lines
    points={4}
    yMin={0}
    yMax={10}
    yTicks={[0, 10]}
    formatY={String}
    series={[{ id: "price", values: [1, 4, 6, 9], tone: "strong", reveal: 1 }]}
  />
);

describe("figuras com medida", () => {
  it("antes da primeira medida, o gráfico de linhas não desenha nada, nem largura negativa nem recorte vazio", () => {
    const html = renderToStaticMarkup(chart);

    expect(html).not.toContain("<svg");
    expect(html).not.toContain("width:-");
    expect(html).not.toContain("clipPath");
  });

  it("o gráfico ocupa a altura do pai mesmo dentro de um pai que não é flex", () => {
    const html = renderToStaticMarkup(chart);

    expect(html).toContain("h-full");
    expect(html).toContain("flex-1");
  });

  it("as barras também esperam a primeira medida", () => {
    const bars = renderToStaticMarkup(
      <Figure.Bars values={[1, 2, 3]} up={[true, false, true]} max={4} ticks={[0, 4]} formatY={String} reveal={1} />,
    );
    expect(bars).not.toContain("<svg");
  });
});
