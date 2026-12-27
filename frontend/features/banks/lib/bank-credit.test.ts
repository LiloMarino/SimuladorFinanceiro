import { describe, expect, it } from "vitest";
import { creditBody, creditReason, type CreditDraft } from "./bank-credit";
import { splitReason, splitTotal } from "./bank-split";

const draft: CreditDraft = {
  grades: { AAA: "10", AA: "20", A: "30", BBB: "40" },
  lines: { PERSONAL: "33,33", MORTGAGE: "33,33", RURAL: "33,34" },
  targetBasel: "15",
  cashReserve: "20",
};

describe("divisão do crédito", () => {
  it("libera o salvar com as duas divisões somando 100%, mesmo com casas decimais", () => {
    expect(splitTotal(draft.grades)).toBe(100);
    expect(splitTotal(draft.lines)).toBe(100);
    expect(creditReason(draft, "0.105")).toBeNull();
    expect(creditBody(draft).grades).toEqual({ AAA: "0.1000", AA: "0.2000", A: "0.3000", BBB: "0.4000" });
  });

  it("diz quanto falta ou sobra na divisão que não fecha", () => {
    expect(splitReason({ AAA: "60", AA: "30" }, "por nota")).toBe("A divisão por nota soma 90%: faltam 10 pontos.");
    expect(creditReason({ ...draft, lines: { PERSONAL: "60", MORTGAGE: "41" } }, "0.105")).toBe(
      "A divisão por linha soma 101%: sobram 1 ponto.",
    );
  });

  it("segura a Basileia alvo abaixo do mínimo", () => {
    expect(creditReason({ ...draft, targetBasel: "8" }, "0.105")).toContain("A Basileia alvo vai de 10,5% a 100%");
  });
});
