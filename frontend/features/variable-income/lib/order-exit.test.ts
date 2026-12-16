import { describe, expect, it } from "vitest";
import type { Order } from "@/types";
import {
  callPriceOf,
  distanceFromToday,
  exitErrorsOf,
  exitScenariosOf,
  freeSharesOf,
  myOrderEntriesOf,
  uncoveredShortOf,
} from "./order-exit";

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

describe("vendido sem recompra aberta", () => {
  const short = { size: "-100" };
  const buy = (overrides: Partial<Order>) => order({ action: "buy", status: "pending", ...overrides });

  it("sem ordem aberta é o vendido inteiro", () => {
    expect(uncoveredShortOf(short, [])).toBe(100);
  });

  it("desconta o que as compras abertas já cobrem", () => {
    expect(uncoveredShortOf(short, [buy({ remaining: "30" })])).toBe(70);
  });

  it("o par de recompra cobre uma vez só, pelas duas pernas", () => {
    const target = buy({ id: "t", group_id: "g", remaining: "40" });
    const protection = buy({ id: "p", group_id: "g", order_type: "stop", limit_price: null, remaining: "40" });
    expect(uncoveredShortOf(short, [target, protection])).toBe(60);
  });

  it("ordem fechada ou de venda não cobre nada", () => {
    expect(uncoveredShortOf(short, [buy({ status: "executed" }), order({ status: "pending", remaining: "50" })])).toBe(
      100,
    );
  });

  it("quem não está vendido não tem o que recomprar", () => {
    expect(uncoveredShortOf({ size: "300" }, [])).toBe(0);
    expect(uncoveredShortOf(undefined, [])).toBe(0);
  });
});

describe("preço de chamada da posição", () => {
  it("lê o preço da operação alavancada, ou nulo sem ela", () => {
    expect(callPriceOf({ leverage: { call_price: "46.15" } } as never)).toBe(46.15);
    expect(callPriceOf({ leverage: { call_price: null } } as never)).toBeNull();
    expect(callPriceOf({ leverage: null })).toBeNull();
    expect(callPriceOf(undefined)).toBeNull();
  });
});

describe("lado de cada preço da saída", () => {
  const sell = { action: "sell", todayPrice: 12.2, callPrice: null } as const;
  const buy = { action: "buy", todayPrice: 40, callPrice: null } as const;
  const clean = (text: string | null | undefined) => text?.replace(/\s/g, " ");

  it("o alvo acima e a proteção abaixo de hoje não têm erro", () => {
    expect(exitErrorsOf({ ...sell, targetPrice: 13.5, protectionPrice: 11.4 })).toEqual({
      target: null,
      protection: null,
    });
  });

  it("preço no lado errado diz por quê, com o preço de hoje", () => {
    const errors = exitErrorsOf({ ...sell, targetPrice: 12.2, protectionPrice: 12.5 });
    expect({ target: errors.target?.replace(/\s/g, " "), protection: errors.protection?.replace(/\s/g, " ") }).toEqual({
      target: "O alvo vende quando o preço sobe: ele fica acima de hoje (R$ 12,20).",
      protection: "A proteção vende quando o preço cai: ela fica abaixo de hoje (R$ 12,20).",
    });
  });

  it("preço ainda não digitado não acusa erro", () => {
    expect(exitErrorsOf({ ...sell, targetPrice: null, protectionPrice: null })).toEqual({
      target: null,
      protection: null,
    });
  });

  it("na recompra o alvo fica abaixo e a proteção acima de hoje", () => {
    expect(exitErrorsOf({ ...buy, targetPrice: 35, protectionPrice: 44 })).toEqual({ target: null, protection: null });
    const errors = exitErrorsOf({ ...buy, targetPrice: 41, protectionPrice: 39 });
    expect({ target: clean(errors.target), protection: clean(errors.protection) }).toEqual({
      target: "O alvo recompra quando o preço cai: ele fica abaixo de hoje (R$ 40,00).",
      protection: "A proteção recompra quando o preço sobe: ela fica acima de hoje (R$ 40,00).",
    });
  });

  it("a proteção da recompra fica abaixo da chamada de margem", () => {
    const withCall = { ...buy, callPrice: 46, targetPrice: 35 };
    expect(clean(exitErrorsOf({ ...withCall, protectionPrice: 47 }).protection)).toBe(
      "A chamada de margem a R$ 46,00 encerra a posição antes: a proteção fica abaixo dela.",
    );
    expect(exitErrorsOf({ ...withCall, protectionPrice: 46 }).protection).not.toBeNull();
    expect(exitErrorsOf({ ...withCall, protectionPrice: 45 }).protection).toBeNull();
  });

  it("a proteção da venda de quem tem margem fica acima da chamada", () => {
    const withCall = { ...sell, todayPrice: 40, callPrice: 28.57, targetPrice: 50 };
    expect(clean(exitErrorsOf({ ...withCall, protectionPrice: 28 }).protection)).toBe(
      "A chamada de margem a R$ 28,57 encerra a posição antes: a proteção fica acima dela.",
    );
    expect(exitErrorsOf({ ...withCall, protectionPrice: 28.57 }).protection).not.toBeNull();
    expect(exitErrorsOf({ ...withCall, protectionPrice: 30 }).protection).toBeNull();
  });

  it("o lado errado de hoje tem precedência sobre a chamada", () => {
    const errors = exitErrorsOf({ ...buy, callPrice: 46, targetPrice: 35, protectionPrice: 38 });
    expect(clean(errors.protection)).toContain("fica acima de hoje");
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
    const { target, protection } = exitScenariosOf("sell", 300, 12.35, 13.5, 11.4);
    expect(target.total).toBeCloseTo(4050);
    expect(target.result).toBeCloseTo(345);
    expect(protection.total).toBeCloseTo(3420);
    expect(protection.result).toBeCloseTo(-285);
  });

  it("na recompra o alvo abaixo do preço médio da venda dá lucro e a proteção acima dá prejuízo", () => {
    const { target, protection } = exitScenariosOf("buy", 100, 40, 35, 44);
    expect(target.total).toBeCloseTo(3500);
    expect(target.result).toBeCloseTo(500);
    expect(protection.total).toBeCloseTo(4400);
    expect(protection.result).toBeCloseTo(-400);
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
