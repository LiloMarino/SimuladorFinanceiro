import { describe, expect, it } from "vitest";
import type { Order } from "@/types";
import {
  attachedLegText,
  callPriceOf,
  LIMIT_REFERENCE,
  convertExitText,
  distanceFromToday,
  exitBaseOf,
  exitErrorsOf,
  exitModeOf,
  exitPercentFromPrice,
  exitPriceFromPercent,
  exitPriceOfText,
  exitScenariosOf,
  formatExitPercent,
  freeSharesOf,
  myOrderEntriesOf,
  parseExitPercent,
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
    attached_exit: null,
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

  it("na ordem de entrada com limite a distância é do limite", () => {
    expect(distanceFromToday(13.5, 12.2, LIMIT_REFERENCE)).toBe("+10,7% do limite");
  });
});

describe("saída anexada na lista de ordens", () => {
  it("o preço aparece em reais e o resultado em % com sinal", () => {
    expect(attachedLegText({ mode: "price", value: 102 }).replace(/\s/g, " ")).toBe("R$ 102,00");
    expect(attachedLegText({ mode: "percent", value: 2 })).toBe("+2,0%");
    expect(attachedLegText({ mode: "percent", value: -2 })).toBe("-2,0%");
  });
});

describe("alvo e proteção em porcentagem", () => {
  it("na venda o lucro está acima do preço médio e a perda abaixo", () => {
    expect(exitPriceFromPercent("sell", 2, 100)).toBe(102);
    expect(exitPriceFromPercent("sell", -2, 100)).toBe(98);
  });

  it("na recompra da venda a descoberto o lucro está abaixo do preço médio e a perda acima", () => {
    expect(exitPriceFromPercent("buy", 2, 100)).toBe(98);
    expect(exitPriceFromPercent("buy", -2, 100)).toBe(102);
  });

  it("o preço sai em centavos, sem resto de ponto flutuante", () => {
    expect(exitPriceFromPercent("sell", 2, 205000)).toBe(209100);
    expect(exitPriceFromPercent("sell", 3.3, 12.35)).toBe(12.76);
  });

  it("o resultado em % desfaz o preço, nos dois lados", () => {
    expect(exitPercentFromPrice("sell", 102, 100)).toBeCloseTo(2);
    expect(exitPercentFromPrice("sell", 98, 100)).toBeCloseTo(-2);
    expect(exitPercentFromPrice("buy", 98, 100)).toBeCloseTo(2);
    expect(exitPercentFromPrice("buy", 102, 100)).toBeCloseTo(-2);
  });

  it("ida e volta devolve o mesmo preço", () => {
    for (const action of ["sell", "buy"] as const) {
      const percent = exitPercentFromPrice(action, 41.37, 40);
      expect(exitPriceFromPercent(action, percent, 40)).toBe(41.37);
    }
  });

  it("sem sinal vale o da perna; o sinal escrito vale como está", () => {
    expect(parseExitPercent("2", "target")).toBe(2);
    expect(parseExitPercent("2,5", "protection")).toBe(-2.5);
    expect(parseExitPercent("-2", "protection")).toBe(-2);
    expect(parseExitPercent("−2", "protection")).toBe(-2);
    expect(parseExitPercent("+2", "target")).toBe(2);
    expect(parseExitPercent("+5", "protection")).toBe(5);
    expect(parseExitPercent("-1", "target")).toBe(-1);
  });

  it("texto sem número não é porcentagem", () => {
    expect(parseExitPercent("", "target")).toBeNull();
    expect(parseExitPercent("+", "target")).toBeNull();
    expect(parseExitPercent("2-3", "target")).toBeNull();
  });

  it("escreve o sinal e uma casa decimal", () => {
    expect(formatExitPercent(2)).toBe("+2,0");
    expect(formatExitPercent(-2.04)).toBe("-2,0");
    expect(formatExitPercent(-0.01)).toBe("+0,0");
    expect(formatExitPercent(10.76)).toBe("+10,8");
  });

  it("o preço do campo vem da conversão em %, na venda e na recompra", () => {
    const sell = { action: "sell", base: 100, mode: "percent" } as const;
    expect(exitPriceOfText({ ...sell, text: "2", leg: "target" })).toBe(102);
    expect(exitPriceOfText({ ...sell, text: "2", leg: "protection" })).toBe(98);
    const cover = { action: "buy", base: 100, mode: "percent" } as const;
    expect(exitPriceOfText({ ...cover, text: "+2", leg: "target" })).toBe(98);
    expect(exitPriceOfText({ ...cover, text: "-2", leg: "protection" })).toBe(102);
  });

  it("em reais o campo é o preço, e sem preço médio a porcentagem não vale", () => {
    const context = { action: "sell", leg: "target" } as const;
    expect(exitPriceOfText({ ...context, text: "13,50", mode: "money", base: 100 })).toBe(13.5);
    expect(exitPriceOfText({ ...context, text: "13,50", mode: "percent", base: null })).toBe(13.5);
    expect(exitModeOf("percent", null)).toBe("money");
    expect(exitModeOf("percent", 100)).toBe("percent");
  });

  it("trocar a unidade converte o valor digitado", () => {
    const sell = { action: "sell", base: 100 } as const;
    expect(convertExitText({ ...sell, text: "102", from: "money", to: "percent", leg: "target" })).toBe("+2,0");
    expect(convertExitText({ ...sell, text: "98", from: "money", to: "percent", leg: "protection" })).toBe("-2,0");
    expect(convertExitText({ ...sell, text: "+2,0", from: "percent", to: "money", leg: "target" })).toBe("102,00");
    expect(convertExitText({ ...sell, text: "2", from: "percent", to: "money", leg: "protection" })).toBe("98,00");
    const cover = { action: "buy", base: 100 } as const;
    expect(convertExitText({ ...cover, text: "98", from: "money", to: "percent", leg: "target" })).toBe("+2,0");
    expect(convertExitText({ ...cover, text: "102", from: "money", to: "percent", leg: "protection" })).toBe("-2,0");
    expect(convertExitText({ ...cover, text: "-2", from: "percent", to: "money", leg: "protection" })).toBe("102,00");
  });

  it("o preço do lado oposto ao da perna volta com o sinal escrito", () => {
    const context = { action: "sell", base: 100, leg: "protection", from: "money", to: "percent" } as const;
    const text = convertExitText({ ...context, text: "110" });
    expect(text).toBe("+10,0");
    expect(exitPriceOfText({ text, mode: "percent", leg: "protection", action: "sell", base: 100 })).toBe(110);
  });

  it("texto vazio ou sem preço médio fica como está", () => {
    const context = { action: "sell", leg: "target", from: "money", to: "percent" } as const;
    expect(convertExitText({ ...context, text: "", base: 100 })).toBe("");
    expect(convertExitText({ ...context, text: "102", base: null })).toBe("102");
  });

  it("a base é o preço médio da posição", () => {
    expect(exitBaseOf({ avg_price: "12.35" })).toBe(12.35);
    expect(exitBaseOf({ avg_price: "0" })).toBeNull();
    expect(exitBaseOf(undefined)).toBeNull();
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
