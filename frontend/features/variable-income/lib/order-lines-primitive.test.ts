import { describe, expect, it, vi } from "vitest";
import type { SeriesAttachedParameter } from "lightweight-charts";
import { orderLinesOf, type OrderLine } from "./order-lines";
import { OrderLinesPrimitive, type OrderLineColors } from "./order-lines-primitive";

const colors: OrderLineColors = {
  lines: { target: "#0a0", protection: "#a00", order: "#444", average: "#666", call: "#a60" },
  card: "#fff",
  text: "#111",
};

// Escala fictícia: 1 real vale 10 pixels e o painel tem 300 de altura
const host = () => {
  const requestUpdate = vi.fn();
  const attached = {
    series: { priceToCoordinate: (price: number) => 300 - price * 10 },
    chart: { paneSize: () => ({ width: 800, height: 300 }) },
    requestUpdate,
  } as unknown as SeriesAttachedParameter;
  return { attached, requestUpdate };
};

const line = (overrides: Partial<OrderLine>): OrderLine => ({
  key: "k",
  kind: "order",
  price: 12,
  title: "Compra limitada",
  parts: ["100"],
  name: "Compra limitada · 100",
  ...overrides,
});

describe("camada das linhas no gráfico", () => {
  it("cada linha ganha a etiqueta do preço no eixo, só quando cabe no painel", () => {
    const primitive = new OrderLinesPrimitive(colors);
    const { attached } = host();
    primitive.attached(attached);
    primitive.setLines([line({ price: 12 }), line({ key: "far", price: 40 })], 12);
    const [inside, outside] = primitive.priceAxisViews();
    expect(inside?.text().replace(/\s/g, " ")).toBe("R$ 12,00");
    expect(inside?.backColor()).toBe(colors.lines.order);
    expect(inside?.visible?.()).toBe(true);
    expect(outside?.visible?.()).toBe(false);
  });

  it("a escala cobre as linhas a até 15% de hoje", () => {
    const primitive = new OrderLinesPrimitive(colors);
    primitive.setLines([line({ price: 13 }), line({ key: "far", price: 20 })], 12);
    expect(primitive.autoscaleInfo()?.priceRange).toEqual({ minValue: 13, maxValue: 13 });
  });

  it("sem linhas não há etiqueta nem mexida na escala", () => {
    const primitive = new OrderLinesPrimitive(colors);
    const { attached, requestUpdate } = host();
    primitive.attached(attached);
    primitive.setLines(orderLinesOf([], undefined), 12);
    expect(primitive.priceAxisViews()).toHaveLength(0);
    expect(primitive.autoscaleInfo()).toBeNull();
    expect(requestUpdate).toHaveBeenCalledOnce();
  });
});
