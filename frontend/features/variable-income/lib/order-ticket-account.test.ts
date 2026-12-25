import { describe, expect, it } from "vitest";
import { ticketAccountSubmitLabel } from "./order-ticket-account";

const manager = { fund_id: 3, name: "Aurora Gestão", role: "manager" } as const;
const sovereign = { fund_id: 0, name: "Fundo Soberano", role: "president" } as const;

describe("ticketAccountSubmitLabel", () => {
  it("comprar e vender pela gestora dizem o ativo e a conta", () => {
    expect(ticketAccountSubmitLabel(manager, "buy", "WEGE3")).toBe("Comprar WEGE3 pela gestora");
    expect(ticketAccountSubmitLabel(manager, "sell", "WEGE3")).toBe("Vender WEGE3 pela gestora");
  });

  it("o Fundo Soberano diz o nome dele", () => {
    expect(ticketAccountSubmitLabel(sovereign, "buy", "WEGE3")).toBe("Comprar pelo Fundo Soberano");
    expect(ticketAccountSubmitLabel(sovereign, "sell", "WEGE3")).toBe("Vender pelo Fundo Soberano");
  });
});
