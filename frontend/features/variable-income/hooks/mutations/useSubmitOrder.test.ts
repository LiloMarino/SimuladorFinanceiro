import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { toast } from "sonner";
import { notifyExecution } from "./useSubmitOrder";

const info = vi.fn();

// O Intl separa o R$ do número com espaço não separável
const lastMessage = () => (info.mock.calls[0]![0] as string).replace(/\s/g, " ");

const response = (quantity: string, total: string) => ({ order_id: "a", status: "EXECUTED", quantity, total });

describe("aviso depois da compra a mercado", () => {
  beforeEach(() => {
    info.mockClear();
    vi.spyOn(toast, "info").mockImplementation(info);
  });
  afterEach(() => vi.restoreAllMocks());

  it("por quantidade, avisa quando saiu menos que o pedido, com o preço que valeu", () => {
    notifyExecution(
      "PETR4",
      { type: "market", action: "buy", validity: "until_canceled", leveraged: false, quantity: "568" },
      response("541", "18404.82"),
    );
    expect(lastMessage()).toContain("Comprou 541 de 568 PETR4: o preço subiu para R$ 34,02");
  });

  it("por quantidade, fica quieto quando saiu o que foi pedido", () => {
    notifyExecution(
      "PETR4",
      { type: "market", action: "buy", validity: "until_canceled", leveraged: false, quantity: "568" },
      response("568", "18403.20"),
    );
    expect(info).not.toHaveBeenCalled();
  });

  it("por valor, avisa sempre, com o total gasto e o que sobrou", () => {
    notifyExecution(
      "PETR4",
      { type: "market", action: "buy", validity: "until_canceled", leveraged: false, amount: "18420.35" },
      response("567", "18411.00"),
    );
    expect(lastMessage()).toContain("Comprou 567 PETR4 por R$ 18.411,00 · sobraram R$ 9,35");
  });

  it("no Máx, avisa o que o servidor contou e gastou", () => {
    notifyExecution(
      "PETR4",
      { type: "market", action: "buy", validity: "until_canceled", leveraged: false, max_size: true },
      response("567", "18411.00"),
    );
    expect(lastMessage()).toContain("Comprou 567 PETR4 por R$ 18.411,00.");
  });
});
