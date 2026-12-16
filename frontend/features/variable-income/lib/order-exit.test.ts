import { describe, expect, it } from "vitest";
import type { Order } from "@/types";
import { distanceFromToday, exitErrorsOf, exitScenariosOf, freeSharesOf, myOrderEntriesOf } from "./order-exit";

const order = (overrides: Partial<Order>): Order =>
  ({
    id: "o1",
    action: "sell",
    order_type: "limit",
    status: "open",
    size: "300",
    remaining: "300",
    limit_price: 13.5,
    trigger_price: null,
    group_id: null,
    ...overrides,
  }) as unknown as Order;

describe("ações livres da posição", () => {
  it("tira o que está reservado e o que está emprestado", () => {
    const position = { size: "300", reserved: "50", lending: { lent: "20" } } as never;
    expect(freeSharesOf(position)).toBe(230);
  });

  it("sem posição ou sem sobra não há o que proteger", () => {
    expect(freeSharesOf(undefined)).toBe(0);
    expect(freeSharesOf({ size: "10", reserved: "10", lending: null })).toBe(0);
  });
});

describe("lado de cada preço da saída", () => {
  it("o alvo acima e a proteção abaixo de hoje não têm erro", () => {
    expect(exitErrorsOf(13.5, 11.4, 12.2)).toEqual({ target: null, protection: null });
  });

  it("preço no lado errado diz por quê, com o preço de hoje", () => {
    const errors = exitErrorsOf(12.2, 12.5, 12.2);
    expect({ target: errors.target?.replace(/\s/g, " "), protection: errors.protection?.replace(/\s/g, " ") }).toEqual({
      target: "O alvo vende quando o preço sobe: ele fica acima de hoje (R$ 12,20).",
      protection: "A proteção vende quando o preço cai: ela fica abaixo de hoje (R$ 12,20).",
    });
  });

  it("preço ainda não digitado não acusa erro", () => {
    expect(exitErrorsOf(null, null, 12.2)).toEqual({ target: null, protection: null });
  });
});

describe("distância até hoje", () => {
  it("mostra o sinal e uma casa decimal", () => {
    expect(distanceFromToday(13.5, 12.2)).toBe("+10,7% de hoje");
    expect(distanceFromToday(null, 12.2)).toBeNull();
  });
});

describe("desfechos da saída", () => {
  it("o alvo dá lucro e a proteção dá prejuízo sobre o preço médio", () => {
    const { target, protection } = exitScenariosOf(300, 12.35, 13.5, 11.4);
    expect(target.total).toBeCloseTo(4050);
    expect(target.result).toBeCloseTo(345);
    expect(protection.total).toBeCloseTo(3420);
    expect(protection.result).toBeCloseTo(-285);
  });
});

describe("suas ordens com par", () => {
  const target = order({ id: "t", group_id: "g" });
  const protection = order({ id: "p", order_type: "stop", limit_price: null, trigger_price: 11.4, group_id: "g" });

  it("as duas pernas viram uma entrada, com o alvo e a proteção separados", () => {
    expect(myOrderEntriesOf([protection, target])).toEqual([{ kind: "pair", target, protection }]);
  });

  it("a ordem avulsa segue a sua posição na lista", () => {
    const single = order({ id: "s" });
    const entries = myOrderEntriesOf([single, target, protection]);
    expect(entries.map((entry) => entry.kind)).toEqual(["single", "pair"]);
  });

  it("a perna cuja irmã saiu da lista segue avulsa", () => {
    expect(myOrderEntriesOf([target])).toEqual([{ kind: "single", order: target }]);
  });
});
