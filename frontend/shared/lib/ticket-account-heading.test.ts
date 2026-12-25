import { describe, expect, it } from "vitest";
import { ticketAccountHeading } from "./ticket-account-heading";

const manager = { fund_id: 3, name: "Aurora Gestão", role: "manager" } as const;
const comanager = { fund_id: 3, name: "Aurora Gestão", role: "comanager" } as const;
const sovereign = { fund_id: 0, name: "Fundo Soberano", role: "president" } as const;

describe("ticketAccountHeading", () => {
  it("a gestora opera 'pela' e o Fundo Soberano 'pelo'", () => {
    expect(ticketAccountHeading(manager)).toBe("Operando pela Aurora Gestão");
    expect(ticketAccountHeading(sovereign)).toBe("Operando pelo Fundo Soberano");
  });

  it("o co-gestor vê o papel dele no cabeçalho", () => {
    expect(ticketAccountHeading(comanager)).toBe("Operando pela Aurora Gestão · você é co-gestor");
  });
});
