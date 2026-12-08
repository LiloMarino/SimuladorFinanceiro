import { describe, expect, it } from "vitest";
import { MIN_PRICE_HEIGHT, PRICE_HEIGHT, TIME_AXIS_HEIGHT } from "./chart-config";
import { cardChartHeight, splitChartHeight } from "./chart-height";

describe("divisão da altura do gráfico", () => {
  it("o card soma o preço, os painéis e o eixo do tempo", () => {
    expect(cardChartHeight(0)).toBe(PRICE_HEIGHT + TIME_AXIS_HEIGHT);
    expect(cardChartHeight(2)).toBe(PRICE_HEIGHT + 2 * 90 + TIME_AXIS_HEIGHT);
  });

  it("a altura do card dividida de volta devolve o preço e os painéis de sempre", () => {
    expect(splitChartHeight(cardChartHeight(2), 2)).toEqual({ price: PRICE_HEIGHT, panel: 90 });
  });

  it("o preço leva o que sobra depois do eixo e dos painéis", () => {
    const { price, panel } = splitChartHeight(636, 2);
    expect(panel).toBe(90);
    expect(price + 2 * panel + TIME_AXIS_HEIGHT).toBe(636);
  });

  it("com mais de três painéis cada um encolhe para 60 px", () => {
    expect(splitChartHeight(700, 4).panel).toBe(60);
  });

  it("sem painéis o preço ocupa tudo menos o eixo", () => {
    expect(splitChartHeight(500, 0).price).toBe(500 - TIME_AXIS_HEIGHT);
  });

  it("sem altura para o mínimo, preço e painéis encolhem juntos e cabem no total", () => {
    const { price, panel } = splitChartHeight(250, 2);
    expect(price).toBeLessThan(MIN_PRICE_HEIGHT);
    expect(price / panel).toBeCloseTo(MIN_PRICE_HEIGHT / 90);
    expect(price + 2 * panel + TIME_AXIS_HEIGHT).toBeCloseTo(250);
  });
});
