import { describe, expect, it } from "vitest";
import { closeNowText, shortGuaranteeRow, trailingDividendRow } from "./leverage-text";

// O formatador de reais usa espaço sem quebra; o teste compara com espaço comum
const plain = (text: string) => text.replaceAll(String.fromCharCode(160), " ");

describe("se encerrar agora", () => {
  it("dinheiro que volta ao caixa, sem renda fixa a liberar", () => {
    expect(plain(closeNowText({ close_cash: "5500", close_fixed_income: "0" }))).toBe(
      "Se encerrar agora, volta R$ 5.500,00 ao caixa.",
    );
  });

  it("a renda fixa só aparece quando há valor a liberar", () => {
    expect(plain(closeNowText({ close_cash: "5500", close_fixed_income: "1200" }))).toBe(
      "Se encerrar agora, volta R$ 5.500,00 ao caixa e R$ 1.200,00 de renda fixa ficam livres.",
    );
  });

  it("caixa negativo vira o que sai do caixa", () => {
    expect(plain(closeNowText({ close_cash: "-300", close_fixed_income: "0" }))).toBe(
      "Se encerrar agora, sai R$ 300,00 do caixa.",
    );
  });

  it("caixa negativo com renda fixa a liberar diz as duas coisas", () => {
    expect(plain(closeNowText({ close_cash: "-300", close_fixed_income: "800" }))).toBe(
      "Se encerrar agora, sai R$ 300,00 do caixa e R$ 800,00 de renda fixa ficam livres.",
    );
  });
});

describe("garantia da venda a descoberto na confirmação", () => {
  const row = (own_cash: string, own_fi: string) => {
    const { value, note } = shortGuaranteeRow({ value: "3812", own_cash, own_fi });
    return [plain(value), plain(note)];
  };

  it("soma o dinheiro da venda e o do caixa numa linha só", () => {
    expect(row("1906", "0")).toEqual(["R$ 5.718,00", "R$ 3.812,00 da venda e R$ 1.906,00 do seu caixa."]);
  });

  it("com renda fixa bloqueada, ela entra na soma e a nota diz que continua rendendo", () => {
    expect(row("1000", "906")).toEqual([
      "R$ 5.718,00",
      "R$ 3.812,00 da venda, R$ 1.000,00 do seu caixa e R$ 906,00 de renda fixa bloqueada, que continua rendendo, mas não dá para resgatar enquanto durar a operação.",
    ]);
  });

  it("sem parte em caixa, a nota só cita o que existe", () => {
    expect(row("0", "1906")).toEqual([
      "R$ 5.718,00",
      "R$ 3.812,00 da venda e R$ 1.906,00 de renda fixa bloqueada, que continua rendendo, mas não dá para resgatar enquanto durar a operação.",
    ]);
  });
});

describe("proventos da venda a descoberto na confirmação", () => {
  it("multiplica o provento por ação dos últimos 12 meses pela quantidade da ordem", () => {
    const row = trailingDividendRow({ quantity: "100", trailing_per_share: "3.2" });

    expect(plain(row!.value)).toBe("R$ 320,00");
    expect(plain(row!.note)).toBe(
      "R$ 3,20 por ação nos últimos 12 meses. As ações são de outra pessoa, e o que a empresa pagar enquanto a venda estiver aberta sai do seu caixa.",
    );
  });

  it("na conta da gestora, a garantia e o provento saem do caixa dela", () => {
    const guarantee = shortGuaranteeRow({ value: "3812", own_cash: "1906", own_fi: "0" }, true);
    const dividends = trailingDividendRow({ quantity: "100", trailing_per_share: "3.2" }, true);

    expect(plain(guarantee.note)).toBe("R$ 3.812,00 da venda e R$ 1.906,00 do caixa da gestora.");
    expect(plain(dividends!.note)).toContain("sai do caixa da gestora.");
  });

  it("sem provento nos últimos 12 meses, a linha não aparece", () => {
    expect(trailingDividendRow({ quantity: "100", trailing_per_share: "0" })).toBeNull();
  });
});
