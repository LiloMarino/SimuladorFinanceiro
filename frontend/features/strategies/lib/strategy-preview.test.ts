import { describe, expect, it } from "vitest";
import { answersView, signalSubject } from "./strategy-preview";

const targets = [{ kind: "stock" as const, ticker: "PETR4", target_pct: 40 }];

describe("signalSubject", () => {
  it("separa o pedido da configuração salva do pedido do rascunho", () => {
    expect(signalSubject("rsi", "PETR4", false)).toBe("rsi/PETR4");
    expect(signalSubject("rsi", "PETR4", true)).toBe("rsi/PETR4/saved");
  });
});

describe("answersView", () => {
  const params = { period: 14, leverage: false, targets };

  it("reconhece os mesmos parâmetros em outra ordem de chaves", () => {
    const event = {
      account: null,
      params: { targets: [{ target_pct: 40, ticker: "PETR4", kind: "stock" as const }], leverage: false, period: 14 },
    };

    expect(answersView(event, "personal", params)).toBe(true);
  });

  it("recusa a resposta de outra conta ou de outros parâmetros", () => {
    expect(answersView({ account: 7, params }, "personal", params)).toBe(false);
    expect(answersView({ account: null, params }, 7, params)).toBe(false);
    expect(answersView({ account: 7, params: { ...params, period: 15 } }, 7, params)).toBe(false);
    expect(answersView({ account: 7, params }, 7, null)).toBe(false);
  });
});
