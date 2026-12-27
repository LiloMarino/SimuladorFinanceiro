import { describe, expect, it } from "vitest";
import { claimStory, gradeDrops, issueRefusal, spreadLabel } from "./company-debt";
import { claim, debt } from "./company.fixture";

describe("emissão de debêntures", () => {
  it("cabe exatamente no que a empresa ainda pode dever", () => {
    expect(issueRefusal(150000, debt)).toBeNull();
  });

  it("acima do limite diz até quanto dá", () => {
    expect(issueRefusal(150000.01, debt)).toBe("Passa do limite: a empresa ainda pode emitir até R$\u00a0150.000,00.");
  });

  it("sem folga nenhuma diz que a empresa já deve o máximo", () => {
    expect(issueRefusal(1, { available: "0.00" })).toBe("A empresa já deve o máximo que o mercado aceita hoje.");
  });

  it("campo vazio não é recusa", () => {
    expect(issueRefusal(0, debt)).toBeNull();
  });

  it("a taxa se lê sobre o CDI", () => {
    expect(spreadLabel("0.025")).toBe("CDI + 2,50% ao ano");
  });

  it("a nota cai quando vai para mais perto de CCC", () => {
    expect(gradeDrops("BBB", "BB")).toBe(true);
    expect(gradeDrops("BBB", "BBB")).toBe(false);
    expect(gradeDrops("BB", "A")).toBe(false);
  });
});

describe("credor da empresa quebrada", () => {
  it("antes de a liquidação pagar, diz até quando ela paga", () => {
    expect(claimStory(claim)).toBe(
      "A empresa devia R$\u00a010.000,00 a você. A liquidação vende o que ela tinha e paga os credores até 30/06/2016, com o que essa venda render.",
    );
  });

  it("depois, diz quanto recebeu", () => {
    expect(claimStory({ ...claim, paid: "4000.00" })).toBe(
      "A empresa devia R$\u00a010.000,00 a você. A liquidação pagou R$\u00a04.000,00, 40% do que ela devia.",
    );
  });
});
