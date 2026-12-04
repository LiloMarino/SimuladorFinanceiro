import { describe, expect, it } from "vitest";
import {
  initialOrderTicketState,
  orderBodyOf,
  orderTicketReducer,
  orderTicketSizeOf,
  previewRequestMatches,
  shortcutEventOf,
  type OrderPrefill,
  type OrderTicketEvent,
  type OrderTicketState,
} from "./order-ticket-state";

const run = (events: OrderTicketEvent[], from: OrderTicketState = initialOrderTicketState()) =>
  events.reduce(orderTicketReducer, from);

const prefill = (overrides: Partial<OrderPrefill> = {}): OrderPrefill => ({
  id: 1,
  action: "sell",
  limitPrice: 12.5,
  source: "Ana",
  ...overrides,
});

describe("estado da boleta", () => {
  it("abre comprando a mercado, por quantidade, sem nada digitado", () => {
    expect(initialOrderTicketState()).toMatchObject({
      action: "buy",
      kind: "market",
      mode: "quantity",
      quantityText: "",
      amountText: "",
      limitText: "",
      maxChosen: false,
      pickSource: null,
    });
  });

  it("o Máx na compra a mercado passa a medir por valor", () => {
    expect(run([{ type: "chooseMax" }])).toMatchObject({ maxChosen: true, mode: "amount" });
  });

  it("o Máx na venda mantém a medida em quantidade", () => {
    const state = run([{ type: "selectAction", action: "sell" }, { type: "chooseMax" }]);
    expect(state).toMatchObject({ maxChosen: true, mode: "quantity" });
  });

  it("digitar ou trocar de lado ou de medida desfaz o Máx", () => {
    const max = run([{ type: "chooseMax" }]);
    expect(orderTicketReducer(max, { type: "typeQuantity", text: "10" }).maxChosen).toBe(false);
    expect(orderTicketReducer(max, { type: "typeAmount", text: "10" }).maxChosen).toBe(false);
    expect(orderTicketReducer(max, { type: "selectAction", action: "sell" }).maxChosen).toBe(false);
    expect(orderTicketReducer(max, { type: "selectMode", mode: "quantity" }).maxChosen).toBe(false);
  });

  it("trocar o tipo da ordem mantém o Máx", () => {
    const max = run([{ type: "chooseMax" }]);
    expect(orderTicketReducer(max, { type: "selectKind", kind: "limit" }).maxChosen).toBe(true);
  });

  it("depois do envio, quantidade, valor e Máx voltam ao início e o preço limite fica", () => {
    const state = run([
      { type: "selectKind", kind: "limit" },
      { type: "typeLimit", text: "10,5" },
      { type: "typeQuantity", text: "100" },
      { type: "sent" },
    ]);
    expect(state).toMatchObject({ quantityText: "", amountText: "", maxChosen: false, limitText: "10,5" });
  });

  it("o preço limite digitado apaga a origem do preenchimento", () => {
    const state = run([
      { type: "prefill", prefill: prefill() },
      { type: "typeLimit", text: "13" },
    ]);
    expect(state.pickSource).toBeNull();
  });
});

describe("preenchimento pelo livro", () => {
  it("prepara a ordem limitada do outro lado, ao preço da oferta", () => {
    const state = run([{ type: "prefill", prefill: prefill() }]);
    expect(state).toMatchObject({
      action: "sell",
      kind: "limit",
      limitText: "12,5",
      pickSource: "Ana",
      appliedPrefill: 1,
    });
  });

  it("mantém a quantidade já digitada", () => {
    const state = run([
      { type: "typeQuantity", text: "40" },
      { type: "prefill", prefill: prefill() },
    ]);
    expect(state.quantityText).toBe("40");
  });

  it("mudar de lado desfaz o Máx; no mesmo lado ele fica", () => {
    const max = run([{ type: "chooseMax" }]);
    expect(orderTicketReducer(max, { type: "prefill", prefill: prefill({ action: "sell" }) }).maxChosen).toBe(false);
    expect(orderTicketReducer(max, { type: "prefill", prefill: prefill({ action: "buy" }) }).maxChosen).toBe(true);
  });

  it("o estado inicial já conta o clique que abriu a boleta como aplicado", () => {
    expect(initialOrderTicketState(prefill({ id: 7 })).appliedPrefill).toBe(7);
  });
});

describe("tamanho da ordem", () => {
  it("compra por quantidade manda a quantidade com ponto decimal", () => {
    const state = run([{ type: "typeQuantity", text: "1,5" }]);
    const sizing = orderTicketSizeOf(state, "CRYPTO");
    expect(sizing).toMatchObject({ fractional: true, quantity: "1.5", byAmount: false, size: { quantity: "1.5" } });
  });

  it("só a cripto aceita fração", () => {
    expect(orderTicketSizeOf(initialOrderTicketState(), "STOCK").fractional).toBe(false);
  });

  it("sem nada digitado a quantidade é zero", () => {
    expect(orderTicketSizeOf(initialOrderTicketState(), "STOCK").quantity).toBe("0");
    expect(orderTicketSizeOf(initialOrderTicketState(), "STOCK").amount).toBe("0");
  });

  it("o valor em reais só vale na compra a mercado", () => {
    const amount = run([
      { type: "selectMode", mode: "amount" },
      { type: "typeAmount", text: "1.000,00" },
    ]);
    expect(orderTicketSizeOf(amount, "STOCK")).toMatchObject({ byAmount: true, size: { amount: "1000.00" } });
    const limit = orderTicketSizeOf(orderTicketReducer(amount, { type: "selectKind", kind: "limit" }), "STOCK");
    expect(limit.byAmount).toBe(false);
    const sell = orderTicketSizeOf(orderTicketReducer(amount, { type: "selectAction", action: "sell" }), "STOCK");
    expect(sell.byAmount).toBe(false);
  });

  it("o preço limite só existe na ordem limitada e vira número", () => {
    const state = run([{ type: "typeLimit", text: "12,50" }]);
    expect(orderTicketSizeOf(state, "STOCK").limitPrice).toBeNull();
    expect(
      orderTicketSizeOf(orderTicketReducer(state, { type: "selectKind", kind: "limit" }), "STOCK").limitPrice,
    ).toBe(12.5);
  });

  it("o Máx vai como intenção", () => {
    const sizing = orderTicketSizeOf(run([{ type: "chooseMax" }]), "STOCK");
    expect(sizing.size).toEqual({ max_size: true });
  });
});

describe("pedido da prévia", () => {
  const sizing = orderTicketSizeOf(run([{ type: "typeQuantity", text: "10" }]), "STOCK");

  it("confere quando o pedido atrasado é o da boleta de agora", () => {
    const request = { action: "buy", ...sizing.size, limit_price: null, leveraged: false } as const;
    expect(previewRequestMatches(request, "buy", sizing.size, null, false)).toBe(true);
  });

  it("não confere enquanto a digitação nova não chegou ao pedido", () => {
    const request = { action: "buy", quantity: "9", limit_price: null, leveraged: false } as const;
    expect(previewRequestMatches(request, "buy", sizing.size, null, false)).toBe(false);
    expect(previewRequestMatches({ ...request, quantity: "10" }, "sell", sizing.size, null, false)).toBe(false);
    expect(previewRequestMatches({ ...request, quantity: "10" }, "buy", sizing.size, 5, false)).toBe(false);
    expect(previewRequestMatches({ ...request, quantity: "10" }, "buy", sizing.size, null, true)).toBe(false);
  });
});

describe("atalhos de fração", () => {
  const context = { byAmount: false, fractional: false, cash: 1000, maxQuantity: "40", margin: false };

  it("Máx e Tudo são a intenção de comprar tudo", () => {
    expect(shortcutEventOf(1, context)).toEqual({ type: "chooseMax" });
  });

  it("a fração preenche a quantidade quando a ordem é por quantidade", () => {
    expect(shortcutEventOf(0.5, context)).toEqual({ type: "fillQuantity", text: "20" });
  });

  it("a fração preenche o valor quando a ordem é por valor", () => {
    const event = shortcutEventOf(0.25, { ...context, byAmount: true });
    expect(event.type).toBe("fillAmount");
    expect(event).toHaveProperty("text");
    expect("text" in event ? event.text : "").toContain("250");
  });
});

describe("corpo da ordem", () => {
  const draft = {
    action: "sell",
    kind: "limit",
    size: { quantity: "5" },
    limitPrice: 9,
    triggerPrice: null,
    validity: "until_canceled",
  } as const;
  const body = {
    action: "sell",
    type: "limit",
    quantity: "5",
    limit_price: 9,
    trigger_price: null,
    validity: "until_canceled",
    leveraged: false,
  };

  it("leva o tamanho digitado", () => {
    expect(orderBodyOf(draft)).toEqual(body);
  });

  it("vende outra quantidade pelo mesmo tipo de ordem", () => {
    expect(orderBodyOf(draft, "2")).toEqual({ ...body, quantity: "2" });
  });

  it("a stop leva o gatilho e a validade escolhida", () => {
    expect(orderBodyOf({ ...draft, kind: "stop", limitPrice: null, triggerPrice: 8, validity: "day" })).toEqual({
      ...body,
      type: "stop",
      limit_price: null,
      trigger_price: 8,
      validity: "day",
    });
  });

  it("só a confirmação da operação alavancada manda leveraged verdadeiro", () => {
    expect(orderBodyOf(draft).leveraged).toBe(false);
    expect(orderBodyOf(draft, undefined, true).leveraged).toBe(true);
  });

  it("a ordem a mercado vai sempre com a validade até cancelar", () => {
    expect(orderBodyOf({ ...draft, kind: "market", limitPrice: null, validity: "day" }).validity).toBe(
      "until_canceled",
    );
  });
});

describe("compra com margem", () => {
  it("ligar a margem trava a boleta na quantidade e tira o Máx do valor", () => {
    const state = run([
      { type: "selectKind", kind: "market" },
      { type: "chooseMax" },
      { type: "toggleMargin", margin: true },
    ]);

    expect(state).toMatchObject({ margin: true, mode: "quantity", maxChosen: false });
  });

  it("trocar a ação desliga a margem", () => {
    const state = run([
      { type: "toggleMargin", margin: true },
      { type: "selectAction", action: "sell" },
    ]);

    expect(state.margin).toBe(false);
  });
});

describe("ordem stop e validade", () => {
  it("abre com a validade até cancelar e sem gatilho digitado", () => {
    expect(initialOrderTicketState()).toMatchObject({ triggerText: "", validity: "until_canceled" });
  });

  it("guarda o gatilho digitado e a validade escolhida", () => {
    const state = run([
      { type: "selectKind", kind: "stop" },
      { type: "typeTrigger", text: "18,5" },
      { type: "selectValidity", validity: "day" },
    ]);
    expect(state).toMatchObject({ kind: "stop", triggerText: "18,5", validity: "day" });
  });

  it("a stop a mercado manda o gatilho como preço da prévia, sem preço limite", () => {
    const state = run([
      { type: "selectKind", kind: "stop" },
      { type: "typeTrigger", text: "18,5" },
    ]);
    expect(orderTicketSizeOf(state, "STOCK")).toMatchObject({
      triggerPrice: 18.5,
      limitPrice: null,
      previewPrice: 18.5,
    });
  });

  it("a stop limitada leva o gatilho e o limite, e a prévia usa o limite", () => {
    const state = run([
      { type: "selectKind", kind: "stop_limit" },
      { type: "typeTrigger", text: "18,5" },
      { type: "typeLimit", text: "18" },
    ]);
    expect(orderTicketSizeOf(state, "STOCK")).toMatchObject({ triggerPrice: 18.5, limitPrice: 18, previewPrice: 18 });
  });

  it("voltar para a ordem limitada deixa o gatilho de fora", () => {
    const state = run([
      { type: "selectKind", kind: "stop" },
      { type: "typeTrigger", text: "18,5" },
      { type: "selectKind", kind: "limit" },
    ]);
    expect(orderTicketSizeOf(state, "STOCK").triggerPrice).toBeNull();
  });
});
