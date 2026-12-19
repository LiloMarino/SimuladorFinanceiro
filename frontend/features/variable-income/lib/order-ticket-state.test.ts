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

const prefill = (overrides: Partial<Extract<OrderPrefill, { kind: "book" }>> = {}): OrderPrefill => ({
  id: 1,
  kind: "book",
  action: "sell",
  limitPrice: 12.5,
  source: "Ana",
  ...overrides,
});

const closePrefill = (overrides: Partial<Extract<OrderPrefill, { kind: "close" }>> = {}): OrderPrefill => ({
  id: 1,
  kind: "close",
  action: "buy",
  quantity: "100",
  ...overrides,
});

describe("estado da boleta", () => {
  it("abre comprando a mercado, por quantidade, sem nada digitado", () => {
    expect(initialOrderTicketState()).toMatchObject({
      action: "buy",
      execution: "market",
      triggered: false,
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
    expect(orderTicketReducer(max, { type: "selectExecution", execution: "limit" }).maxChosen).toBe(true);
  });

  it("depois do envio, quantidade, valor e Máx voltam ao início e o preço limite fica", () => {
    const state = run([
      { type: "selectExecution", execution: "limit" },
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
      execution: "limit",
      triggered: false,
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

  it("a oferta clicada vira ordem limitada sem gatilho, mesmo com o gatilho ligado", () => {
    const state = run([
      { type: "toggleTrigger", triggered: true },
      { type: "typeTrigger", text: "18,5" },
      { type: "prefill", prefill: prefill() },
    ]);
    expect(state).toMatchObject({ execution: "limit", triggered: false });
    expect(orderTicketSizeOf(state, "STOCK").triggerPrice).toBeNull();
  });

  it("mudar de lado desfaz o Máx; no mesmo lado ele fica", () => {
    const max = run([{ type: "chooseMax" }]);
    expect(orderTicketReducer(max, { type: "prefill", prefill: prefill({ action: "sell" }) }).maxChosen).toBe(false);
    expect(orderTicketReducer(max, { type: "prefill", prefill: prefill({ action: "buy" }) }).maxChosen).toBe(true);
  });

  it("a boleta que abre com o preenchimento já nasce preenchida e o conta como aplicado", () => {
    expect(initialOrderTicketState(prefill({ id: 7 }))).toMatchObject({
      action: "sell",
      execution: "limit",
      limitText: "12,5",
      appliedPrefill: 7,
    });
  });
});

describe("preenchimento do encerramento da posição", () => {
  it("prepara a ordem a mercado do lado que desfaz a operação, com a quantidade inteira", () => {
    const state = run([{ type: "prefill", prefill: closePrefill() }]);
    expect(state).toMatchObject({
      action: "buy",
      execution: "market",
      triggered: false,
      mode: "quantity",
      quantityText: "100",
      maxChosen: false,
      margin: false,
      pickSource: null,
      appliedPrefill: 1,
    });
  });

  it("desfaz o limite, o gatilho e o Máx de antes", () => {
    const state = run([
      { type: "selectExecution", execution: "limit" },
      { type: "toggleTrigger", triggered: true },
      { type: "chooseMax" },
      { type: "prefill", prefill: closePrefill({ action: "sell", quantity: "40" }) },
    ]);
    expect(state).toMatchObject({
      action: "sell",
      execution: "market",
      triggered: false,
      quantityText: "40",
      maxChosen: false,
    });
    expect(orderTicketSizeOf(state, "STOCK")).toMatchObject({ byAmount: false, quantity: "40" });
  });

  it("a boleta que abre com o encerramento já nasce preenchida", () => {
    expect(initialOrderTicketState(closePrefill({ id: 3 }))).toMatchObject({
      action: "buy",
      execution: "market",
      quantityText: "100",
      appliedPrefill: 3,
    });
  });

  it("o atalho da boleta preenche só a quantidade inteira, sem mexer no resto", () => {
    const state = run([
      { type: "selectAction", action: "sell" },
      { type: "selectExecution", execution: "limit" },
      { type: "typeLimit", text: "10,5" },
      { type: "fillClose", quantity: "250" },
    ]);
    expect(state).toMatchObject({
      action: "sell",
      execution: "limit",
      limitText: "10,5",
      quantityText: "250",
      mode: "quantity",
    });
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
    const limit = orderTicketSizeOf(
      orderTicketReducer(amount, { type: "selectExecution", execution: "limit" }),
      "STOCK",
    );
    expect(limit.byAmount).toBe(false);
    const sell = orderTicketSizeOf(orderTicketReducer(amount, { type: "selectAction", action: "sell" }), "STOCK");
    expect(sell.byAmount).toBe(false);
  });

  it("o preço limite só existe na ordem limitada e vira número", () => {
    const state = run([{ type: "typeLimit", text: "12,50" }]);
    expect(orderTicketSizeOf(state, "STOCK").limitPrice).toBeNull();
    expect(
      orderTicketSizeOf(orderTicketReducer(state, { type: "selectExecution", execution: "limit" }), "STOCK").limitPrice,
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
  const context = { byAmount: false, fractional: false, cash: 1000, maxQuantity: "40", margin: false, oco: false };

  it("O Máx é a intenção de comprar tudo", () => {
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
    execution: "limit",
    triggered: false,
    size: { quantity: "5" },
    oco: false,
    limitPrice: 9,
    triggerPrice: null,
    targetPrice: null,
    protectionPrice: null,
    attachedExit: null,
  } as const;
  const body = {
    action: "sell",
    type: "limit",
    quantity: "5",
    limit_price: 9,
    trigger_price: null,
    leveraged: false,
  };

  it("leva o tamanho digitado", () => {
    expect(orderBodyOf(draft)).toEqual(body);
  });

  it("vende outra quantidade pelo mesmo tipo de ordem", () => {
    expect(orderBodyOf(draft, "2")).toEqual({ ...body, quantity: "2" });
  });

  it("não leva validade: a ordem vale até executar ou ser cancelada", () => {
    expect(orderBodyOf(draft)).not.toHaveProperty("validity");
  });

  it.each([
    { execution: "market", triggered: false, type: "market" },
    { execution: "limit", triggered: false, type: "limit" },
    { execution: "market", triggered: true, type: "stop" },
    { execution: "limit", triggered: true, type: "stop_limit" },
  ] as const)("a execução $execution com gatilho $triggered envia $type", ({ execution, triggered, type }) => {
    expect(orderBodyOf({ ...draft, execution, triggered }).type).toBe(type);
  });

  it("a ordem com gatilho leva o gatilho", () => {
    expect(orderBodyOf({ ...draft, execution: "market", triggered: true, limitPrice: null, triggerPrice: 8 })).toEqual({
      ...body,
      type: "stop",
      limit_price: null,
      trigger_price: 8,
    });
  });

  it("só a confirmação da operação alavancada manda leveraged verdadeiro", () => {
    expect(orderBodyOf(draft).leveraged).toBe(false);
    expect(orderBodyOf(draft, undefined, true).leveraged).toBe(true);
  });

  it("a ordem sem saída anexada não leva o campo", () => {
    expect(orderBodyOf(draft)).not.toHaveProperty("attached_exit");
  });
});

describe("saída anexada à ordem de entrada", () => {
  const attached = (events: OrderTicketEvent[] = []) =>
    run([{ type: "toggleExit", withExit: true }, { type: "typeQuantity", text: "10" }, ...events]);

  it("abre desligada e o envio a desliga", () => {
    expect(initialOrderTicketState().withExit).toBe(false);
    expect(run([{ type: "sent" }], attached()).withExit).toBe(false);
  });

  it("o gatilho, outro lado e a saída em par desligam a saída anexada", () => {
    expect(run([{ type: "toggleTrigger", triggered: true }], attached()).withExit).toBe(false);
    expect(run([{ type: "selectAction", action: "sell" }], attached()).withExit).toBe(false);
    expect(run([{ type: "selectOco", action: "sell", quantity: "5" }], attached()).withExit).toBe(false);
    expect(run([{ type: "selectExecution", execution: "limit" }], attached()).withExit).toBe(true);
  });

  it("a compra a mercado em R$ leva os preços e o preço do alvo fica acima de hoje", () => {
    const state = attached([
      { type: "typeTarget", text: "102,00" },
      { type: "typeProtection", text: "98,00" },
    ]);
    const sizing = orderTicketSizeOf(state, "STOCK", null, 100);
    expect(sizing).toMatchObject({ targetPrice: 102, protectionPrice: 98, exitBase: 100 });
    expect(orderBodyOf({ ...state, ...sizing })).toMatchObject({
      type: "market",
      attached_exit: { target: { mode: "price", value: 102 }, protection: { mode: "price", value: 98 } },
    });
  });

  it("em % a base é o limite e o servidor recebe o resultado, não o preço", () => {
    const state = attached([
      { type: "selectExecution", execution: "limit" },
      { type: "typeLimit", text: "50,00" },
      { type: "selectExitMode", leg: "target", mode: "percent", base: 50 },
      { type: "selectExitMode", leg: "protection", mode: "percent", base: 50 },
      { type: "typeTarget", text: "+2" },
      { type: "typeProtection", text: "2" },
    ]);
    const sizing = orderTicketSizeOf(state, "STOCK", null, 100);
    expect(sizing).toMatchObject({ exitBase: 50, targetPrice: 51, protectionPrice: 49 });
    expect(orderBodyOf({ ...state, ...sizing }).attached_exit).toEqual({
      target: { mode: "percent", value: 2 },
      protection: { mode: "percent", value: -2 },
    });
  });

  it("na venda a descoberto o alvo em % fica abaixo da base e a proteção acima", () => {
    const state = run([
      { type: "selectAction", action: "sell" },
      { type: "toggleExit", withExit: true },
      { type: "selectExitMode", leg: "target", mode: "percent", base: 100 },
      { type: "selectExitMode", leg: "protection", mode: "percent", base: 100 },
      { type: "typeTarget", text: "+2" },
      { type: "typeProtection", text: "-2" },
    ]);
    expect(orderTicketSizeOf(state, "STOCK", null, 100)).toMatchObject({ targetPrice: 98, protectionPrice: 102 });
  });

  it("sem os dois preços não há saída para enviar", () => {
    const state = attached([{ type: "typeTarget", text: "102" }]);
    expect(orderTicketSizeOf(state, "STOCK", null, 100)).toMatchObject({ targetPrice: 102, attachedExit: null });
  });

  it("a saída em par usa a base da posição, não a da entrada", () => {
    const state = run([
      { type: "selectOco", action: "sell", quantity: "5" },
      { type: "typeTarget", text: "102" },
    ]);
    expect(orderTicketSizeOf(state, "STOCK", 80, 100)).toMatchObject({ exitBase: 80, attachedExit: null });
  });
});

describe("compra com margem", () => {
  it("ligar a margem trava a boleta na quantidade e tira o Máx do valor", () => {
    const state = run([
      { type: "selectExecution", execution: "market" },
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

describe("chave do gatilho", () => {
  it("abre sem gatilho ligado nem digitado", () => {
    expect(initialOrderTicketState()).toMatchObject({ triggered: false, triggerText: "" });
  });

  it("A mercado e Limitada seguem marcadas com o gatilho ligado ou desligado", () => {
    const states = [
      run([]),
      run([{ type: "toggleTrigger", triggered: true }]),
      run([
        { type: "selectExecution", execution: "limit" },
        { type: "toggleTrigger", triggered: true },
      ]),
      run([
        { type: "toggleTrigger", triggered: true },
        { type: "toggleTrigger", triggered: false },
      ]),
    ];
    for (const state of states) expect(["market", "limit"]).toContain(state.execution);
  });

  it("ligar o gatilho mantém a execução escolhida", () => {
    const state = run([
      { type: "selectExecution", execution: "limit" },
      { type: "toggleTrigger", triggered: true },
    ]);
    expect(state).toMatchObject({ execution: "limit", triggered: true });
  });

  it("guarda o gatilho digitado", () => {
    const state = run([
      { type: "toggleTrigger", triggered: true },
      { type: "typeTrigger", text: "18,5" },
    ]);
    expect(state).toMatchObject({ triggered: true, triggerText: "18,5" });
  });

  it("o stop a mercado manda o gatilho como preço da prévia, sem preço limite", () => {
    const state = run([
      { type: "toggleTrigger", triggered: true },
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
      { type: "selectExecution", execution: "limit" },
      { type: "toggleTrigger", triggered: true },
      { type: "typeTrigger", text: "18,5" },
      { type: "typeLimit", text: "18" },
    ]);
    expect(orderTicketSizeOf(state, "STOCK")).toMatchObject({ triggerPrice: 18.5, limitPrice: 18, previewPrice: 18 });
  });

  it("desligar o gatilho deixa o preço dele de fora", () => {
    const state = run([
      { type: "toggleTrigger", triggered: true },
      { type: "typeTrigger", text: "18,5" },
      { type: "toggleTrigger", triggered: false },
    ]);
    expect(orderTicketSizeOf(state, "STOCK").triggerPrice).toBeNull();
  });

  it("o valor em reais não vale com o gatilho ligado", () => {
    const state = run([
      { type: "selectMode", mode: "amount" },
      { type: "typeAmount", text: "1.000,00" },
      { type: "toggleTrigger", triggered: true },
    ]);
    expect(orderTicketSizeOf(state, "STOCK").byAmount).toBe(false);
  });
});

describe("saída em par (alvo e proteção)", () => {
  const oco = (from?: OrderTicketState) => run([{ type: "selectOco", action: "sell", quantity: "300" }], from);

  it("abre com as ações livres, a mercado, sem gatilho nem margem", () => {
    const withTrigger = run([
      { type: "selectAction", action: "sell" },
      { type: "toggleTrigger", triggered: true },
    ]);
    expect(oco(withTrigger)).toMatchObject({
      oco: true,
      action: "sell",
      execution: "market",
      triggered: false,
      margin: false,
      mode: "quantity",
      quantityText: "300",
    });
  });

  it("a quantidade segue editável: o jogador pode digitar menos", () => {
    expect(run([{ type: "typeQuantity", text: "100" }], oco()).quantityText).toBe("100");
  });

  it("sair do par (outra execução ou outro lado) limpa o modo", () => {
    expect(run([{ type: "selectExecution", execution: "limit" }], oco()).oco).toBe(false);
    expect(run([{ type: "selectAction", action: "buy" }], oco()).oco).toBe(false);
  });

  it("enviar a ordem zera o par e os preços", () => {
    const state = run(
      [{ type: "typeTarget", text: "13,50" }, { type: "typeProtection", text: "11,40" }, { type: "sent" }],
      oco(),
    );
    expect(state).toMatchObject({ oco: false, targetText: "", protectionText: "", quantityText: "" });
  });

  it("os preços entram no tamanho só no modo do par", () => {
    const typed = run(
      [
        { type: "typeTarget", text: "13,50" },
        { type: "typeProtection", text: "11,40" },
      ],
      oco(),
    );
    expect(orderTicketSizeOf(typed, "STOCK")).toMatchObject({ targetPrice: 13.5, protectionPrice: 11.4 });
    expect(orderTicketSizeOf({ ...typed, oco: false }, "STOCK")).toMatchObject({
      targetPrice: null,
      protectionPrice: null,
    });
  });

  it("em % o preço do par vem do preço médio e o servidor recebe reais", () => {
    const typed = run(
      [
        { type: "selectExitMode", leg: "target", mode: "percent", base: 100 },
        { type: "selectExitMode", leg: "protection", mode: "percent", base: 100 },
        { type: "typeTarget", text: "+2" },
        { type: "typeProtection", text: "-2" },
      ],
      oco(),
    );
    const sizing = orderTicketSizeOf(typed, "STOCK", 100);
    expect(sizing).toMatchObject({ targetPrice: 102, protectionPrice: 98, exitBase: 100 });
    expect(orderBodyOf({ ...typed, ...sizing })).toMatchObject({ trigger_price: 98, target_price: 102 });
  });

  it("sem preço médio o texto em % não vira preço", () => {
    const typed = run(
      [
        { type: "selectExitMode", leg: "target", mode: "percent", base: null },
        { type: "typeTarget", text: "13,50" },
      ],
      oco(),
    );
    expect(orderTicketSizeOf(typed, "STOCK")).toMatchObject({ targetPrice: 13.5 });
  });

  it("trocar a unidade reescreve só a perna escolhida", () => {
    const typed = run(
      [
        { type: "typeTarget", text: "102" },
        { type: "typeProtection", text: "98" },
        { type: "selectExitMode", leg: "target", mode: "percent", base: 100 },
      ],
      oco(),
    );
    expect(typed).toMatchObject({
      targetText: "+2,0",
      targetMode: "percent",
      protectionText: "98",
      protectionMode: "money",
    });
    const back = run([{ type: "selectExitMode", leg: "target", mode: "money", base: 100 }], typed);
    expect(back).toMatchObject({ targetText: "102,00", targetMode: "money" });
  });

  it("na recompra o alvo em % fica abaixo do preço médio da venda", () => {
    const typed = run(
      [
        { type: "selectExitMode", leg: "target", mode: "percent", base: 100 },
        { type: "typeTarget", text: "+2" },
      ],
      run([{ type: "selectOco", action: "buy", quantity: "10" }]),
    );
    expect(orderTicketSizeOf(typed, "STOCK", 100).targetPrice).toBe(98);
  });

  it("o corpo é uma ordem stop com a proteção no gatilho e o alvo ao lado, sem alavancagem", () => {
    const state = run(
      [
        { type: "typeTarget", text: "13,50" },
        { type: "typeProtection", text: "11,40" },
      ],
      oco(),
    );
    const sizing = orderTicketSizeOf(state, "STOCK");
    expect(orderBodyOf({ ...state, ...sizing }, undefined, true)).toEqual({
      action: "sell",
      type: "stop",
      quantity: "300",
      limit_price: null,
      trigger_price: 11.4,
      target_price: 13.5,
      leveraged: false,
    });
  });

  it("o Máx do par é uma quantidade escrita, nunca a intenção", () => {
    const context = { byAmount: false, fractional: false, cash: 0, maxQuantity: "300", margin: false, oco: true };
    expect(shortcutEventOf(1, context)).toEqual({ type: "fillQuantity", text: "300" });
  });
});

describe("faixa da ordem executada", () => {
  const purchase = { action: "buy", quantity: "300", price: 12.35 } as const;
  const sale = { action: "sell", quantity: "100", price: 40 } as const;

  it("a compra executada guarda a faixa até o jogador mexer na boleta", () => {
    const state = run([{ type: "filled", fill: purchase }]);
    expect(state.fill).toEqual(purchase);
    expect(run([{ type: "typeQuantity", text: "5" }], state).fill).toBeNull();
    expect(run([{ type: "selectAction", action: "sell" }], state).fill).toBeNull();
  });

  it("a venda executada guarda a faixa do mesmo jeito", () => {
    const state = run([{ type: "filled", fill: sale }]);
    expect(state.fill).toEqual(sale);
    expect(run([{ type: "selectOco", action: "buy", quantity: "100" }], state).fill).toBeNull();
  });
});

describe("saída em par da recompra", () => {
  it("abre na compra, com a quantidade do vendido, a mercado e sem margem", () => {
    const state = run([{ type: "selectOco", action: "buy", quantity: "100" }]);
    expect(state).toMatchObject({ action: "buy", oco: true, quantityText: "100", triggered: false, margin: false });
    expect(orderTicketSizeOf(state, "STOCK").byAmount).toBe(false);
  });

  it("leva a compra: o alvo é o limite e a proteção, o gatilho", () => {
    const state = run([
      { type: "selectOco", action: "buy", quantity: "100" },
      { type: "typeTarget", text: "35,00" },
      { type: "typeProtection", text: "44,00" },
    ]);
    expect(orderBodyOf({ ...state, ...orderTicketSizeOf(state, "STOCK") })).toMatchObject({
      action: "buy",
      type: "stop",
      quantity: "100",
      trigger_price: 44,
      target_price: 35,
      leveraged: false,
    });
  });
});
