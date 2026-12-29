import { describe, expect, it } from "vitest";
import type { OrderPreview } from "@/types";
import { closeShortcutOf, readOrderTicket, ticketBadgesOf } from "./order-ticket-reading";
import {
  initialOrderTicketState,
  orderTicketReducer,
  orderTicketSizeOf,
  type OrderTicketDraft,
  type OrderTicketEvent,
} from "./order-ticket-state";

const preview = (overrides: Partial<OrderPreview> = {}): OrderPreview => ({
  price: "10.00",
  quantity: "5",
  total: "50.00",
  cash_before: "1000.00",
  cash_after: "950.00",
  max_quantity: "100",
  held: "0",
  reserved: "0",
  lent: "0",
  held_after: "5",
  max_short_quantity: null,
  networth_share_after: "0.01",
  profit: null,
  tax: null,
  tax_parts: [],
  tax_free_cause: null,
  month_sales_before: null,
  month_sales_after: null,
  exemption_limit: "20000.00",
  tax_due_date: null,
  sovereign: null,
  leverage: null,
  fund_leverage: null,
  ...overrides,
});

const draft = (events: OrderTicketEvent[], requestMatches = true, leveraged = false): OrderTicketDraft => {
  const state = events.reduce(orderTicketReducer, initialOrderTicketState());
  return { ...state, ...orderTicketSizeOf(state, "STOCK"), requestMatches, leveraged };
};

const leveragePreview = (overrides: Partial<NonNullable<OrderPreview["leverage"]>> = {}) => ({
  side: "short" as const,
  quantity: "100",
  value: "4000.00",
  own_cash: "2000.00",
  own_fi: "0.00",
  loan: "0.00",
  monthly_cost: "10.00",
  call_price: "46.15",
  trailing_per_share: "0",
  refusal: null,
  note: null,
  ...overrides,
});

const sovereignPreview = (overrides: Partial<NonNullable<OrderPreview["sovereign"]>> = {}) => ({
  issuer: "Petrobras",
  is_fund: false,
  stake_before: "0",
  stake_after: "0.01",
  ceiling: "0.2",
  room: "1000",
  max_limit: "cash" as const,
  allied: false,
  refusal: null,
  note: null,
  ...overrides,
});

const read = (
  ticket: OrderTicketDraft,
  order: OrderPreview | undefined,
  flags: {
    previewFailed?: boolean;
    todayPrice?: number;
    sovereign?: boolean;
    managedFundBuysQuota?: boolean;
    uncoveredShort?: number;
    callPrice?: number | null;
  } = {},
) =>
  readOrderTicket({
    ticket,
    ticker: "PETR4",
    preview: order,
    previewFailed: flags.previewFailed ?? false,
    locked: false,
    sovereign: flags.sovereign ?? false,
    managedFundBuysQuota: flags.managedFundBuysQuota ?? false,
    todayPrice: flags.todayPrice ?? 10,
    uncoveredShort: flags.uncoveredShort ?? 0,
    callPrice: flags.callPrice ?? null,
  });

describe("leitura da boleta", () => {
  it("a ordem que cabe no caixa pode sair", () => {
    const reading = read(draft([{ type: "typeQuantity", text: "10" }]), preview());
    expect(reading).toMatchObject({ canSubmit: true, invalidSize: false, blockedReason: null });
    expect(reading.submitLabel.replace(/\s/g, " ")).toBe("Comprar 10 PETR4 · R$ 50,00");
  });

  it("sem tamanho digitado, o botão pede a quantidade", () => {
    expect(read(draft([]), preview()).blockedReason).toBe("Digite a quantidade.");
  });

  it("quantidade acima do que o caixa paga trava a ordem e diz até quanto", () => {
    const reading = read(draft([{ type: "typeQuantity", text: "101" }]), preview());
    expect(reading).toMatchObject({ invalidSize: true, canSubmit: false });
    expect(reading.blockedReason).toBe("O caixa paga até 100.");
  });

  it("enquanto o pedido atrasado não alcança a tela, a ordem espera a prévia", () => {
    const reading = read(draft([{ type: "typeQuantity", text: "10" }], false), preview());
    expect(reading).toMatchObject({ canSubmit: false, blockedReason: "Conferindo a ordem…" });
  });

  it("prévia que falhou pede para atualizar", () => {
    const reading = read(draft([{ type: "typeQuantity", text: "10" }]), undefined, { previewFailed: true });
    expect(reading.blockedReason).toBe("Atualize a prévia antes de enviar.");
  });

  it("venda sem posição na conta pessoal abre venda a descoberto e diz isso", () => {
    const events: OrderTicketEvent[] = [
      { type: "selectAction", action: "sell" },
      { type: "typeQuantity", text: "100" },
    ];
    const reading = read(
      draft(events, true, true),
      preview({ held: "0", max_quantity: "0", leverage: leveragePreview() }),
    );
    expect(reading).toMatchObject({ canSubmit: true, invalidSize: false });
    expect(reading.submitLabel).toContain("Vender a descoberto");
    expect(reading.quantityHint).toContain("venda a descoberto");
  });

  it("venda sem posição fora da conta pessoal não passa do que se tem", () => {
    const events: OrderTicketEvent[] = [
      { type: "selectAction", action: "sell" },
      { type: "typeQuantity", text: "100" },
    ];
    const reading = read(draft(events), preview({ held: "0", max_quantity: "0" }));
    expect(reading).toMatchObject({ canSubmit: false, invalidSize: true });
  });

  it("na venda, o texto cita as ações emprestadas e pede a devolução", () => {
    const events: OrderTicketEvent[] = [
      { type: "selectAction", action: "sell" },
      { type: "typeQuantity", text: "100" },
    ];
    const reading = read(draft(events), preview({ held: "100", reserved: "0", lent: "100", max_quantity: "0" }));
    expect(reading.quantityHint).toBe("Máx = 0: 100 das suas 100 estão emprestadas (peça a devolução).");
    expect(reading.quantityError).toBe(
      "Você tem 0 disponíveis (100 das suas 100 estão emprestadas (peça a devolução)).",
    );
  });

  it("na venda, o texto soma ordens abertas e ações emprestadas", () => {
    const events: OrderTicketEvent[] = [
      { type: "selectAction", action: "sell" },
      { type: "typeQuantity", text: "100" },
    ];
    const reading = read(draft(events), preview({ held: "100", reserved: "30", lent: "70", max_quantity: "0" }));
    expect(reading.quantityHint).toBe(
      "Máx = 0: 100 das suas 100 já estão em ordens abertas e estão emprestadas (peça a devolução).",
    );
  });

  it("a recusa da garantia trava a ordem alavancada e vira o motivo do botão", () => {
    const events: OrderTicketEvent[] = [
      { type: "selectAction", action: "sell" },
      { type: "typeQuantity", text: "100" },
    ];
    const refusal = "A garantia de R$ 6.000,00 passa do caixa livre.";
    const reading = read(draft(events, true, true), preview({ leverage: leveragePreview({ refusal }) }));
    expect(reading).toMatchObject({ canSubmit: false, blockedReason: refusal });
  });

  it("compra com margem passa do caixa até onde a margem alcança e diz isso no botão", () => {
    const events: OrderTicketEvent[] = [
      { type: "toggleMargin", margin: true },
      { type: "typeQuantity", text: "100" },
    ];
    const reading = read(
      draft(events, true, true),
      preview({ max_quantity: "150", leverage: leveragePreview({ side: "margin", loan: "2000.00" }) }),
    );
    expect(reading.canSubmit).toBe(true);
    expect(reading.quantityHint).toBe("Com a margem, paga até 150.");
  });

  it("com margem o botão diz só a operação, sem quantidade nem valor", () => {
    const events: OrderTicketEvent[] = [
      { type: "toggleMargin", margin: true },
      { type: "typeQuantity", text: "2561" },
    ];
    const reading = read(
      draft(events, true, true),
      preview({ leverage: leveragePreview({ side: "margin", loan: "2000.00" }) }),
    );
    expect(reading.submitLabel).toBe("Comprar com margem");
  });

  it("com margem e gatilho o botão programa a compra", () => {
    const events: OrderTicketEvent[] = [
      { type: "toggleMargin", margin: true },
      { type: "selectExecution", execution: "limit" },
      { type: "toggleTrigger", triggered: true },
      { type: "typeQuantity", text: "2561" },
    ];
    const reading = read(draft(events, true, true), preview({ leverage: leveragePreview({ side: "margin" }) }));
    expect(reading.submitLabel).toBe("Programar compra com margem");
  });

  it("a dica da margem separa o milhar da quantidade", () => {
    const events: OrderTicketEvent[] = [{ type: "toggleMargin", margin: true }];
    const reading = read(draft(events, true, true), preview({ max_quantity: "2561" }));
    expect(reading.quantityHint).toBe("Com a margem, paga até 2.561.");
  });

  it("na venda a descoberto a dica diz quanto se tem, com o milhar, e que o resto vende a descoberto", () => {
    const events: OrderTicketEvent[] = [{ type: "selectAction", action: "sell" }];
    const reading = read(
      draft(events, true, true),
      preview({ held: "1200", max_quantity: "1200", leverage: leveragePreview() }),
    );
    expect(reading.quantityHint).toBe("Você tem 1.200. Acima disso, vende a descoberto.");
  });

  it("na venda a dica diz até quantas ações a garantia sustenta vender a descoberto", () => {
    const events: OrderTicketEvent[] = [{ type: "selectAction", action: "sell" }];
    const reading = read(
      draft(events, true, true),
      preview({ held: "1200", max_quantity: "1200", max_short_quantity: "3500", leverage: leveragePreview() }),
    );
    expect(reading.quantityHint).toBe(
      "Você tem 1.200. Acima disso, vende a descoberto. A garantia de hoje sustenta até 3.500 vendidas a descoberto.",
    );
  });

  it("na compra de quem está vendido a dica diz que comprar mais recompra tudo e abre comprada", () => {
    const reading = read(draft([]), preview({ held: "-100", max_quantity: "500" }));
    expect(reading.quantityHint).toBe(
      "Você está vendido em 100: comprar até essa quantidade recompra. Comprar mais recompra tudo e abre comprada com o resto.",
    );
  });

  it("na compra de quem não está vendido a dica segue a de hoje", () => {
    const reading = read(draft([]), preview({ held: "100", max_quantity: "500" }));
    expect(reading.quantityHint).toContain("O caixa paga até 500.");
  });

  it("com posição zero a dica de hoje fica", () => {
    const events: OrderTicketEvent[] = [{ type: "selectAction", action: "sell" }];
    const reading = read(draft(events, true, true), preview({ held: "0", max_quantity: "0" }));
    expect(reading.quantityHint).toBe("Você não tem PETR4: vender abre uma venda a descoberto.");
  });

  it("com a posição vendida a dica diz que vender aumenta a venda a descoberto e até quanto a garantia sustenta", () => {
    const events: OrderTicketEvent[] = [{ type: "selectAction", action: "sell" }];
    const reading = read(
      draft(events, true, true),
      preview({ held: "-11837", max_quantity: "0", max_short_quantity: "4200", leverage: leveragePreview() }),
    );
    expect(reading.quantityHint).toBe(
      "Você está vendido em 11.837 PETR4: vender aumenta a venda a descoberto. A garantia de hoje sustenta vender mais 4.200.",
    );
  });

  it("com a posição vendida e sem garantia a dica diz que não sustenta vender mais", () => {
    const events: OrderTicketEvent[] = [{ type: "selectAction", action: "sell" }];
    const reading = read(
      draft(events, true, true),
      preview({ held: "-100", max_quantity: "0", max_short_quantity: "0", leverage: leveragePreview() }),
    );
    expect(reading.quantityHint).toBe(
      "Você está vendido em 100 PETR4: vender aumenta a venda a descoberto. A garantia de hoje não sustenta vender mais.",
    );
  });

  it("a prévia de outra ordem não dá dica nem erro à quantidade", () => {
    const events: OrderTicketEvent[] = [{ type: "typeQuantity", text: "500" }];
    const reading = read(draft(events, false), preview({ max_quantity: "179" }));
    expect(reading.quantityHint).toBeNull();
    expect(reading).toMatchObject({ invalidSize: false, maxQuantity: "0", blockedReason: "Conferindo a ordem…" });
  });

  it("na margem, enquanto a prévia não chega, o campo fica sem dica nem erro", () => {
    const events: OrderTicketEvent[] = [
      { type: "toggleMargin", margin: true },
      { type: "typeQuantity", text: "500" },
    ];
    const reading = read(draft(events, false, true), preview({ max_quantity: "0" }));
    expect(reading.quantityHint).toBeNull();
    expect(reading.invalidSize).toBe(false);
  });

  it("sem prévia nenhuma o campo fica sem dica", () => {
    const events: OrderTicketEvent[] = [{ type: "selectAction", action: "sell" }];
    expect(read(draft(events, true, true), undefined).quantityHint).toBeNull();
  });

  it("onde não há venda a descoberto a dica da venda segue a de hoje", () => {
    const events: OrderTicketEvent[] = [{ type: "selectAction", action: "sell" }];
    const reading = read(draft(events), preview({ held: "1200", max_quantity: "1200" }));
    expect(reading.quantityHint).toBe("Máx = 1.200, tudo o que você tem.");
  });

  it("a ordem com gatilho sem margem programa a compra ou a venda", () => {
    const buy: OrderTicketEvent[] = [
      { type: "toggleTrigger", triggered: true },
      { type: "typeQuantity", text: "10" },
    ];
    expect(read(draft(buy), preview()).submitLabel).toBe("Programar compra de 10 PETR4");
    const sell: OrderTicketEvent[] = [{ type: "selectAction", action: "sell" }, ...buy];
    expect(read(draft(sell), preview()).submitLabel).toBe("Programar venda de 10 PETR4");
  });

  it("compra por valor acima do caixa trava e diz quanto o caixa tem", () => {
    const events: OrderTicketEvent[] = [
      { type: "selectMode", mode: "amount" },
      { type: "typeAmount", text: "5.000,00" },
    ];
    const reading = read(draft(events), preview());
    expect(reading).toMatchObject({ overCash: true, invalidSize: true });
    expect(reading.amountError.replace(/\s/g, " ")).toBe("O caixa tem R$ 1.000,00.");
  });

  it("o Máx usa a quantidade estimada pela prévia", () => {
    const reading = read(draft([{ type: "chooseMax" }]), preview({ quantity: "40" }));
    expect(reading).toMatchObject({ quantityNumber: 40, amountNumber: 1000, canSubmit: true });
  });

  it("o Máx na compra a mercado gasta o caixa inteiro e a dica se chama Máx", () => {
    const reading = read(draft([{ type: "chooseMax" }]), preview({ quantity: "40" }));
    expect(reading.quantityHint).toBe("Máx: o caixa inteiro. A quantidade final é contada no envio.");
    expect(reading.amountNumber).toBe(1000);
  });

  it("a stop sem gatilho digitado pede o gatilho", () => {
    const events: OrderTicketEvent[] = [
      { type: "toggleTrigger", triggered: true },
      { type: "typeQuantity", text: "10" },
    ];
    expect(read(draft(events), preview()).blockedReason).toBe("Digite o preço do gatilho.");
  });

  it("gatilho igual ao preço atual trava a ordem e diz o preço", () => {
    const events: OrderTicketEvent[] = [
      { type: "toggleTrigger", triggered: true },
      { type: "typeQuantity", text: "10" },
      { type: "typeTrigger", text: "10" },
    ];
    const reading = read(draft(events), preview(), { todayPrice: 10 });
    expect(reading).toMatchObject({ canSubmit: false, triggerDirection: null });
    expect(reading.blockedReason?.replace(/\s/g, " ")).toBe(
      "O gatilho precisa ficar acima ou abaixo do preço atual, R$ 10,00.",
    );
  });

  it("gatilho abaixo do preço atual dispara na queda e libera a ordem", () => {
    const events: OrderTicketEvent[] = [
      { type: "toggleTrigger", triggered: true },
      { type: "typeQuantity", text: "10" },
      { type: "typeTrigger", text: "9" },
    ];
    expect(read(draft(events), preview(), { todayPrice: 10 })).toMatchObject({
      canSubmit: true,
      triggerDirection: "fall",
    });
  });

  it("a nota do Diário do Pregão traz o total da compra do fundo", () => {
    const reading = read(draft([{ type: "typeQuantity", text: "5" }]), preview({ sovereign: sovereignPreview() }), {
      sovereign: true,
    });
    expect(reading.sovereignNote?.replace(/\s/g, " ")).toBe(
      "Sai no Diário do Pregão de amanhã: Fundo Soberano compra R$ 50,00 em ações da Petrobras.",
    );
  });

  it("a nota do Diário some quando a boleta mostra a recusa do fundo", () => {
    const refusal = "Sem o número de ações em circulação, o fundo não compra esta empresa.";
    const reading = read(
      draft([{ type: "typeQuantity", text: "5" }]),
      preview({ sovereign: sovereignPreview({ refusal }) }),
      { sovereign: true },
    );
    expect(reading).toMatchObject({ sovereignNote: null, canSubmit: false, blockedReason: refusal });
  });

  it("a nota do Diário não usa a prévia de outro pedido", () => {
    const reading = read(
      draft([{ type: "typeQuantity", text: "5" }], false),
      preview({ total: "999999999999.48", sovereign: sovereignPreview() }),
      { sovereign: true },
    );
    expect(reading.sovereignNote).toContain("compra —");
    expect(reading.sovereignNote).not.toContain("999");
  });
});

describe("conta que compra cota de gestora", () => {
  const quota = sovereignPreview({ issuer: "Aurora Gestão", is_fund: true });

  it("com o Fundo Soberano ativo a cota se compra como uma ação", () => {
    const reading = read(draft([{ type: "typeQuantity", text: "5" }]), preview({ sovereign: quota }), {
      sovereign: true,
    });
    expect(reading).toMatchObject({ canSubmit: true, blockedReason: null });
  });

  it("com a conta de uma gestora ativa a cota fica bloqueada e diz o porquê", () => {
    const reading = read(draft([{ type: "typeQuantity", text: "5" }]), preview(), { managedFundBuysQuota: true });
    expect(reading).toMatchObject({
      canSubmit: false,
      blockedReason: "A gestora não compra cota de gestora.",
    });
  });
});

describe("Máx do Fundo Soberano", () => {
  const byCeiling = preview({
    quantity: "200000",
    total: "2000000.00",
    cash_before: "500000000.00",
    max_quantity: "200000",
    sovereign: sovereignPreview({ max_limit: "ceiling", room: "200000" }),
  });

  it("quando o teto limita, a dica do Máx diz que cabe no teto de 20%", () => {
    const reading = read(draft([{ type: "chooseMax" }]), byCeiling, { sovereign: true });
    expect(reading.amountHint).toBe("Máx: o que cabe no teto de 20%. A quantidade final é contada no envio.");
  });

  it("quando o teto limita, o campo do valor mostra o total da compra e não o caixa inteiro", () => {
    const reading = read(draft([{ type: "chooseMax" }]), byCeiling, { sovereign: true });
    expect(reading.amountShown.replace(/\s/g, " ")).toBe("R$ 2.000.000,00");
  });

  it("quando o caixa limita, a dica e o campo seguem os de hoje", () => {
    const byCash = preview({ quantity: "40", sovereign: sovereignPreview({ max_limit: "cash" }) });
    const reading = read(draft([{ type: "chooseMax" }]), byCash, { sovereign: true });
    expect(reading.amountHint).toBe("Máx: o caixa inteiro. A quantidade final é contada no envio.");
    expect(reading.amountShown.replace(/\s/g, " ")).toBe("R$ 1.000,00");
  });

  it("a quantidade acima do teto trava e diz até quanto cabe", () => {
    const reading = read(draft([{ type: "typeQuantity", text: "300000" }]), byCeiling, { sovereign: true });
    expect(reading).toMatchObject({ invalidSize: true, canSubmit: false });
    expect(reading.blockedReason).toBe("O teto de 20% deixa comprar até 200.000.");
  });
});

describe("selos do cabeçalho", () => {
  const badges = (events: OrderTicketEvent[], leveraged = false) =>
    ticketBadgesOf(draft(events, true, leveraged)).map((badge) => badge.label);

  it("a ordem comum não leva selo", () => {
    expect(badges([])).toEqual([]);
    expect(badges([{ type: "selectExecution", execution: "limit" }])).toEqual([]);
  });

  it("o gatilho dá o nome que o mercado usa: Stop a mercado, Stop limitada na limitada", () => {
    expect(badges([{ type: "toggleTrigger", triggered: true }])).toEqual(["Stop"]);
    expect(
      badges([
        { type: "selectExecution", execution: "limit" },
        { type: "toggleTrigger", triggered: true },
      ]),
    ).toEqual(["Stop limitada"]);
  });

  it("a compra com margem leva o selo, e os dois aparecem juntos", () => {
    expect(badges([{ type: "toggleMargin", margin: true }], true)).toEqual(["Com margem"]);
    expect(
      badges(
        [
          { type: "toggleMargin", margin: true },
          { type: "toggleTrigger", triggered: true },
        ],
        true,
      ),
    ).toEqual(["Stop", "Com margem"]);
  });

  it("a venda a descoberto não leva o selo de margem", () => {
    expect(badges([{ type: "selectAction", action: "sell" }], true)).toEqual([]);
  });
});

describe("atalho de encerrar a operação", () => {
  it("quem está vendido recompra a quantidade inteira, no lado da compra", () => {
    const close = { action: "buy", quantity: "1200" } as const;
    expect(closeShortcutOf("buy", close)).toEqual({ label: "Recomprar 1.200 (zera a vendida)", quantity: "1200" });
    expect(closeShortcutOf("sell", close)).toBeNull();
  });

  it("quem está com margem vende a quantidade inteira, no lado da venda", () => {
    const close = { action: "sell", quantity: "300" } as const;
    expect(closeShortcutOf("sell", close)).toEqual({ label: "Vender 300 (zera a margem)", quantity: "300" });
    expect(closeShortcutOf("buy", close)).toBeNull();
  });

  it("sem operação alavancada não há atalho", () => {
    expect(closeShortcutOf("buy", null)).toBeNull();
  });
});

describe("saída em par na leitura", () => {
  const ocoTicket = (extra: OrderTicketEvent[] = []) =>
    draft([{ type: "selectAction", action: "sell" }, { type: "selectOco", action: "sell", quantity: "300" }, ...extra]);
  const prices = (target: string, protection: string): OrderTicketEvent[] => [
    { type: "typeTarget", text: target },
    { type: "typeProtection", text: protection },
  ];
  const held = preview({ max_quantity: "300", held: "300", price: null, total: "0.00" });

  it("leva o selo OCO", () => {
    expect(ticketBadgesOf(ocoTicket()).map((badge) => badge.label)).toContain("OCO");
  });

  it("pede os dois preços antes de liberar o botão", () => {
    expect(read(ocoTicket(), held).blockedReason).toBe("Digite o preço do alvo.");
    expect(read(ocoTicket([{ type: "typeTarget", text: "13,50" }]), held).blockedReason).toBe(
      "Digite o preço da proteção.",
    );
  });

  it("alvo e proteção do lado certo liberam a ordem mesmo sem preço de mercado", () => {
    const reading = read(ocoTicket(prices("13,50", "9,00")), held);
    expect(reading).toMatchObject({ canSubmit: true, blockedReason: null });
    expect(reading.submitLabel).toBe("Programar saída de 300 PETR4");
  });

  it("a proteção que não fica abaixo de hoje trava a ordem e diz o motivo", () => {
    const reading = read(ocoTicket(prices("13,50", "10,50")), held);
    expect(reading.canSubmit).toBe(false);
    expect(reading.exitErrors.protection?.replace(/\s/g, " ")).toBe(
      "A proteção vende quando o preço cai: ela fica abaixo de hoje (R$ 10,00).",
    );
  });

  it("o alvo que não fica acima de hoje trava a ordem e diz o motivo", () => {
    const reading = read(ocoTicket(prices("9,50", "9,00")), held);
    expect(reading.canSubmit).toBe(false);
    expect(reading.exitErrors.target?.replace(/\s/g, " ")).toBe(
      "O alvo vende quando o preço sobe: ele fica acima de hoje (R$ 10,00).",
    );
  });

  it("a dica da quantidade diz que a saída vale para as ações livres", () => {
    expect(read(ocoTicket(), held).quantityHint).toBe("Você tem 300 livres. A saída vale para todas, ou digite menos.");
  });

  it("quantidade acima das ações livres trava a ordem", () => {
    const reading = read(ocoTicket([{ type: "typeQuantity", text: "301" }, ...prices("13,50", "9,00")]), held);
    expect(reading).toMatchObject({ invalidSize: true, canSubmit: false });
  });
});

describe("saída em par da recompra na leitura", () => {
  const buyOco = (extra: OrderTicketEvent[] = []) =>
    draft([{ type: "selectOco", action: "buy", quantity: "100" }, ...extra]);
  const prices = (target: string, protection: string): OrderTicketEvent[] => [
    { type: "typeTarget", text: target },
    { type: "typeProtection", text: protection },
  ];
  const shorted = preview({ held: "-100", max_quantity: "5", price: "10", total: "1000.00" });
  const flags = { todayPrice: 40, uncoveredShort: 100 };

  it("alvo abaixo e proteção acima de hoje liberam a ordem, mesmo com o caixa menor que a compra", () => {
    const reading = read(buyOco(prices("35,00", "44,00")), shorted, flags);
    expect(reading).toMatchObject({ canSubmit: true, blockedReason: null, maxQuantity: "100" });
    expect(reading.submitLabel).toBe("Programar saída de 100 PETR4");
  });

  it("o alvo que não fica abaixo de hoje trava a ordem e diz o motivo", () => {
    const reading = read(buyOco(prices("41,00", "44,00")), shorted, flags);
    expect(reading.canSubmit).toBe(false);
    expect(reading.exitErrors.target?.replace(/\s/g, " ")).toBe(
      "O alvo recompra quando o preço cai: ele fica abaixo de hoje (R$ 40,00).",
    );
  });

  it("a proteção acima da chamada de margem trava a ordem e diz o motivo", () => {
    const reading = read(buyOco(prices("35,00", "44,00")), shorted, { ...flags, callPrice: 43 });
    expect(reading.canSubmit).toBe(false);
    expect(reading.blockedReason?.replace(/\s/g, " ")).toBe(
      "A chamada de margem a R$ 43,00 encerra a posição antes: a proteção fica abaixo dela.",
    );
  });

  it("a proteção da venda de quem tem margem abaixo da chamada trava a ordem", () => {
    const margin = draft([
      { type: "selectAction", action: "sell" },
      { type: "selectOco", action: "sell", quantity: "100" },
      ...prices("50,00", "28,00"),
    ]);
    const held = preview({ max_quantity: "100", held: "100", price: null, total: "0.00" });
    const reading = read(margin, held, { todayPrice: 40, callPrice: 28.57 });
    expect(reading.canSubmit).toBe(false);
    expect(reading.exitErrors.protection?.replace(/\s/g, " ")).toBe(
      "A chamada de margem a R$ 28,57 encerra a posição antes: a proteção fica acima dela.",
    );
  });

  it("a dica da quantidade desconta o que já tem recompra aberta", () => {
    expect(read(buyOco(), shorted, flags).quantityHint).toBe(
      "Você está vendido em 100. A saída recompra todas, ou digite menos.",
    );
    expect(
      read(buyOco([{ type: "typeQuantity", text: "70" }]), shorted, { ...flags, uncoveredShort: 70 }).quantityHint,
    ).toBe(
      "Você está vendido em 100, e 30 já têm recompra aberta. A saída vale para as 70 restantes, ou digite menos.",
    );
  });

  it("quantidade acima do vendido sem recompra aberta trava a ordem", () => {
    const reading = read(buyOco([{ type: "typeQuantity", text: "101" }, ...prices("35,00", "44,00")]), shorted, flags);
    expect(reading).toMatchObject({ invalidSize: true, canSubmit: false });
    expect(reading.quantityError).toBe("Só 100 do que você vendeu ainda não tem recompra aberta.");
  });
});

describe("saída anexada à ordem de entrada na leitura", () => {
  const withExit = (events: OrderTicketEvent[], todayPrice = 40): OrderTicketDraft => {
    const all: OrderTicketEvent[] = [
      { type: "typeQuantity", text: "5" },
      ...events,
      { type: "toggleExit", withExit: true },
    ];
    const state = all.reduce(orderTicketReducer, initialOrderTicketState());
    return { ...state, ...orderTicketSizeOf(state, "STOCK", null, todayPrice), requestMatches: true, leveraged: false };
  };
  const prices = (target: string, protection: string): OrderTicketEvent[] => [
    { type: "typeTarget", text: target },
    { type: "typeProtection", text: protection },
  ];
  const market = preview({ price: "40.00", total: "200.00" });

  it("pede os dois preços antes de liberar o botão", () => {
    expect(read(withExit([]), market, { todayPrice: 40 }).blockedReason).toBe("Digite o preço do alvo.");
    expect(read(withExit(prices("42,00", "")), market, { todayPrice: 40 }).blockedReason).toBe(
      "Digite o preço da proteção.",
    );
  });

  it("alvo acima e proteção abaixo de hoje liberam a compra a mercado", () => {
    const reading = read(withExit(prices("42,00", "38,00")), market, { todayPrice: 40 });
    expect(reading).toMatchObject({ canSubmit: true, blockedReason: null, exitAction: "sell" });
  });

  it("o alvo abaixo de hoje trava a compra e diz o motivo", () => {
    const reading = read(withExit(prices("39,00", "38,00")), market, { todayPrice: 40 });
    expect(reading.canSubmit).toBe(false);
    expect(reading.exitErrors.target?.replace(/\s/g, " ")).toBe(
      "O alvo vende quando o preço sobe: ele fica acima de hoje (R$ 40,00).",
    );
  });

  it("na Limitada a referência é o limite e não o fechamento", () => {
    const limited = withExit([
      { type: "selectExecution", execution: "limit" },
      { type: "typeLimit", text: "30,00" },
      ...prices("35,00", "28,00"),
    ]);
    const reading = read(limited, preview({ price: "30.00", total: "150.00" }), { todayPrice: 40 });
    expect(reading).toMatchObject({ canSubmit: true, exitReferencePrice: 30 });
    const wrong = read(
      withExit([
        { type: "selectExecution", execution: "limit" },
        { type: "typeLimit", text: "30,00" },
        ...prices("29,00", "28,00"),
      ]),
      preview({ price: "30.00", total: "150.00" }),
      { todayPrice: 40 },
    );
    expect(wrong.exitErrors.target?.replace(/\s/g, " ")).toBe(
      "O alvo vende quando o preço sobe: ele fica acima do limite (R$ 30,00).",
    );
  });

  it("em % o alvo negativo e a proteção positiva ficam do lado errado", () => {
    const wrong = read(
      withExit([
        { type: "selectExitMode", leg: "target", mode: "percent", base: 40 },
        { type: "selectExitMode", leg: "protection", mode: "percent", base: 40 },
        ...prices("-2", "+2"),
      ]),
      market,
      { todayPrice: 40 },
    );
    expect(wrong.canSubmit).toBe(false);
    expect(wrong.exitErrors.target).not.toBeNull();
    expect(wrong.exitErrors.protection).not.toBeNull();
  });

  it("a venda a descoberto anexa uma recompra: o alvo fica abaixo de hoje", () => {
    const shortSell = withExit([{ type: "selectAction", action: "sell" }, ...prices("38,00", "42,00")]);
    const reading = read(shortSell, market, { todayPrice: 40 });
    expect(reading).toMatchObject({
      exitAction: "buy",
      canSubmit: true,
      exitErrors: { target: null, protection: null },
    });
  });
});
