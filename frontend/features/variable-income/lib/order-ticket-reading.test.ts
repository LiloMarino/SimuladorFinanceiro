import { describe, expect, it } from "vitest";
import type { OrderPreview } from "@/types";
import { readOrderTicket } from "./order-ticket-reading";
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
  networth_share_after: "0.01",
  profit: null,
  tax: null,
  month_sales_after: null,
  exemption_limit: "20000.00",
  tax_due_date: null,
  sovereign: null,
  leverage: null,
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
  allied: false,
  refusal: null,
  note: null,
  ...overrides,
});

const read = (
  ticket: OrderTicketDraft,
  order: OrderPreview | undefined,
  flags: { previewFailed?: boolean; todayPrice?: number; sovereign?: boolean } = {},
) =>
  readOrderTicket({
    ticket,
    ticker: "PETR4",
    preview: order,
    previewFailed: flags.previewFailed ?? false,
    locked: false,
    sovereign: flags.sovereign ?? false,
    quotaOnFundAccount: false,
    managedFundBuysQuota: false,
    todayPrice: flags.todayPrice ?? 10,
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
    expect(reading.submitLabel).toContain("Comprar com margem");
    expect(reading.quantityHint).toContain("margem");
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

  it("a stop sem gatilho digitado pede o gatilho", () => {
    const events: OrderTicketEvent[] = [
      { type: "selectKind", kind: "stop" },
      { type: "typeQuantity", text: "10" },
    ];
    expect(read(draft(events), preview()).blockedReason).toBe("Digite o preço do gatilho.");
  });

  it("gatilho igual ao preço atual trava a ordem e diz o preço", () => {
    const events: OrderTicketEvent[] = [
      { type: "selectKind", kind: "stop" },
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
      { type: "selectKind", kind: "stop" },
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
