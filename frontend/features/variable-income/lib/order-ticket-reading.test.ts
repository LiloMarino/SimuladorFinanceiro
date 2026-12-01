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
  held_after: "5",
  networth_share_after: "0.01",
  profit: null,
  tax: null,
  month_sales_after: null,
  exemption_limit: "20000.00",
  tax_due_date: null,
  sovereign: null,
  ...overrides,
});

const draft = (events: OrderTicketEvent[], requestMatches = true): OrderTicketDraft => {
  const state = events.reduce(orderTicketReducer, initialOrderTicketState());
  return { ...state, ...orderTicketSizeOf(state, "STOCK"), requestMatches };
};

const read = (ticket: OrderTicketDraft, order: OrderPreview | undefined, flags: { previewFailed?: boolean } = {}) =>
  readOrderTicket({
    ticket,
    ticker: "PETR4",
    preview: order,
    previewFailed: flags.previewFailed ?? false,
    locked: false,
    sovereign: false,
    quotaOnFundAccount: false,
    managedFundBuysQuota: false,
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

  it("venda sem posição mostra o aviso no lugar do formulário", () => {
    const reading = read(draft([{ type: "selectAction", action: "sell" }]), preview({ held: "0" }));
    expect(reading.noPosition).toBe(true);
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
});
