import { describe, expect, it } from "vitest";
import type { Order, Position } from "@/types";
import { autoscaleRangeOf, labelOf, orderLinesOf, stackLabels } from "./order-lines";

const order = (overrides: Partial<Order>): Order =>
  ({
    id: "o1",
    action: "sell",
    order_type: "limit",
    status: "pending",
    size: "300",
    remaining: "300",
    limit_price: null,
    trigger_price: null,
    group_id: null,
    attached_exit: null,
    ...overrides,
  }) as unknown as Order;

const position = (overrides: Partial<Position>): Position =>
  ({ size: "300", avg_price: "12", leverage: null, ...overrides }) as unknown as Position;

// O espaço do formatador é inseparável; o teste compara com espaço comum
const plain = (text: string) => text.replace(/\s/g, " ");
const textOf = (line: ReturnType<typeof orderLinesOf>[number], today = 12, pin: "above" | "below" | null = null) => {
  const { title, rest } = labelOf(line, today, pin);
  return plain(rest === "" ? title : `${title} · ${rest}`);
};

describe("linhas da posição comprada com saída em par", () => {
  const lines = orderLinesOf(
    [
      order({ id: "t", limit_price: 13.15, group_id: "g" }),
      order({ id: "p", order_type: "stop", trigger_price: 11.4, group_id: "g" }),
    ],
    position({}),
  );

  it("traz o preço médio, o alvo e a proteção", () => {
    expect(lines.map((line) => line.kind)).toEqual(["average", "target", "protection"]);
    expect(lines.map((line) => line.price)).toEqual([12, 13.15, 11.4]);
  });

  it("diz o que cada perna faz e o resultado em R$ se executar", () => {
    expect(textOf(lines[0]!)).toBe("Preço médio · 300 ações");
    expect(textOf(lines[1]!)).toBe("Alvo · vende 300 · +R$ 345,00");
    expect(textOf(lines[2]!)).toBe("Proteção · vende 300 · −R$ 180,00");
  });
});

describe("linhas da posição vendida a descoberto", () => {
  const lines = orderLinesOf(
    [
      order({ id: "t", action: "buy", limit_price: 10, remaining: "200", group_id: "g" }),
      order({ id: "p", action: "buy", order_type: "stop", trigger_price: 12.6, remaining: "200", group_id: "g" }),
    ],
    position({
      size: "-200",
      avg_price: "12",
      leverage: { side: "short", call_price: 18 } as unknown as Position["leverage"],
    }),
  );

  it("recomprar abaixo do preço médio é lucro e acima é prejuízo", () => {
    expect(textOf(lines.find((line) => line.kind === "target")!)).toBe("Alvo · recompra 200 · +R$ 400,00");
    expect(textOf(lines.find((line) => line.kind === "protection")!)).toBe("Proteção · recompra 200 · −R$ 120,00");
  });

  it("a chamada de margem fica acima do preço e hachura o lado de cima", () => {
    const call = lines.find((line) => line.kind === "call")!;
    expect(call.price).toBe(18);
    expect(call.hatch).toBe("above");
    expect(textOf(call)).toBe("Chamada de margem · encerra a posição à força");
  });
});

describe("compra alavancada", () => {
  it("a chamada de margem hachura o lado de baixo", () => {
    const lines = orderLinesOf(
      [],
      position({ leverage: { side: "margin", call_price: 7 } as unknown as Position["leverage"] }),
    );
    expect(lines.find((line) => line.kind === "call")?.hatch).toBe("below");
  });
});

describe("ordem avulsa", () => {
  it("não tem resultado, só o que faz", () => {
    const lines = orderLinesOf(
      [
        order({ id: "a", action: "buy", limit_price: 11, remaining: "100" }),
        order({ id: "b", order_type: "stop", trigger_price: 10.5 }),
      ],
      position({}),
    );
    const orders = lines.filter((line) => line.kind === "order");
    expect(orders.map((line) => textOf(line))).toEqual(["Compra limitada · 100", "Venda stop · 300"]);
    expect(orders.map((line) => line.price)).toEqual([11, 10.5]);
  });

  it("ordem executada ou cancelada não vira linha", () => {
    const lines = orderLinesOf([order({ status: "executed", limit_price: 11 })], undefined);
    expect(lines).toEqual([]);
  });
});

describe("sem posição", () => {
  it("não tem preço médio nem chamada de margem", () => {
    const lines = orderLinesOf([order({ limit_price: 11 })], undefined);
    expect(lines.map((line) => line.kind)).toEqual(["order"]);
    expect(orderLinesOf([], undefined)).toEqual([]);
    expect(orderLinesOf([], position({ size: "0" }))).toEqual([]);
  });
});

describe("linha longe do preço de hoje", () => {
  const far = orderLinesOf(
    [
      order({ id: "t", limit_price: 15, group_id: "g" }),
      order({ id: "p", order_type: "stop", trigger_price: 11.4, group_id: "g" }),
    ],
    position({ avg_price: "12.2" }),
  );

  it("fica de fora da escala quando passa de 15% e entra quando está perto", () => {
    expect(autoscaleRangeOf(far, 12.2)).toEqual({ min: 11.4, max: 12.2 });
    expect(
      autoscaleRangeOf(
        far.filter((line) => line.price === 15),
        12.2,
      ),
    ).toBeNull();
  });

  it("presa na borda a etiqueta leva a seta, o preço e a distância", () => {
    const target = far.find((line) => line.kind === "target")!;
    expect(textOf(target, 12.2, "above")).toBe("▲ Alvo · vende 300 · +R$ 840,00 · R$ 15,00 (+23,0%)");
  });
});

describe("etiquetas que se encostam", () => {
  it("descem até guardar o espaço e voltam quando já estão afastadas", () => {
    expect(stackLabels([100, 105, 200], 24, 12, 400)).toEqual([100, 124, 200]);
  });

  it("o bloco sobe quando passa do fim do painel", () => {
    expect(stackLabels([380, 385, 390], 24, 12, 400)).toEqual([352, 376, 400]);
  });

  it("devolve a altura de cada etiqueta na ordem da entrada", () => {
    expect(stackLabels([200, 100], 24, 12, 400)).toEqual([200, 100]);
  });
});
