import { describe, expect, it } from "vitest";
import { closeNowText, trailingDividendRow } from "./leverage-text";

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

describe("proventos da venda a descoberto na confirmação", () => {
  it("multiplica o provento por ação dos últimos 12 meses pela quantidade da ordem", () => {
    const row = trailingDividendRow({ quantity: "100", trailing_per_share: "1.5" });
    expect(plain(row.value)).toBe("R$ 150,00");
    expect(plain(row.note)).toContain("R$ 1,50 por ação nos últimos 12 meses");
  });

  it("sem provento nos últimos 12 meses, diz que o ativo não pagou", () => {
    const row = trailingDividendRow({ quantity: "100", trailing_per_share: "0" });
    expect(plain(row.value)).toBe("R$ 0,00");
    expect(row.note).toBe("O ativo não pagou provento nos últimos 12 meses.");
  });
});
