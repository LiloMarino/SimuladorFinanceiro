import { describe, expect, it } from "vitest";
import type { StatementRow } from "@/types";
import { groupByDay } from "./statement-days";
import { isForcedCut, noCashNote, statementDescription, typeGroup } from "./statement-types";

const quantity = (value: string) => value.replace(".", ",");

function row(overrides: Partial<StatementRow>): StatementRow {
  return {
    id: 1,
    date: "2026-12-30",
    event_type: "STOCK_BUY",
    amount: "100.00",
    delta: "-100.00",
    balance_after: "900.00",
    ticker: "PETR4",
    asset_class: "STOCK",
    quantity: "100",
    detail: null,
    sessions: null,
    derivative_code: null,
    ...overrides,
  };
}

describe("lançamentos sem efeito no caixa", () => {
  it("diz a nota própria da garantia bloqueada, da liberada e do juro somado ao empréstimo", () => {
    expect(noCashNote(row({ event_type: "LEVERAGE_FI_BLOCK", delta: "0" }))).toBe(
      "Sem efeito no caixa · o título não pode ser resgatado enquanto servir de garantia",
    );
    expect(noCashNote(row({ event_type: "LEVERAGE_FI_UNBLOCK", delta: "0" }))).toBe(
      "Sem efeito no caixa · o título volta a poder ser resgatado",
    );
    expect(noCashNote(row({ event_type: "LEVERAGE_LOAN_CAPITALIZED", delta: "0.00" }))).toBe(
      "Sem efeito no caixa · a dívida da margem subiu",
    );
  });

  it("os dois lados do corte forçado também avisam que não mexeram no caixa", () => {
    expect(noCashNote(row({ event_type: "LEVERAGE_FORCED_BUYBACK", delta: "0" }))).toBe(
      "Sem efeito no caixa · a posição vendida foi zerada",
    );
    expect(noCashNote(row({ event_type: "LEVERAGE_FORCED_SALE", delta: "0" }))).toBe(
      "Sem efeito no caixa · a posição comprada foi vendida",
    );
  });

  it("os lançamentos de alavancagem ficam no grupo Alavancagem", () => {
    expect(typeGroup("LEVERAGE_FI_BLOCK")).toBe("LEVERAGE");
    expect(typeGroup("LEVERAGE_FI_UNBLOCK")).toBe("LEVERAGE");
    expect(typeGroup("LEVERAGE_LOAN_CAPITALIZED")).toBe("LEVERAGE");
  });
});

describe("corte forçado", () => {
  it("a compra e a venda cortadas levam o selo e dizem a quantidade", () => {
    const forcedBuy = row({ event_type: "STOCK_BUY_FORCED", quantity: "60" });
    const forcedSale = row({ event_type: "STOCK_SELL_FORCED", quantity: "60", delta: "1500.00" });
    expect(isForcedCut(forcedBuy.event_type)).toBe(true);
    expect(isForcedCut(forcedSale.event_type)).toBe(true);
    expect(statementDescription(forcedBuy, quantity)).toBe("Compra de 60 ações");
    expect(statementDescription(forcedSale, quantity)).toBe("Venda de 60 ações");
  });

  it("a venda a descoberto e a recompra comuns não levam o selo", () => {
    expect(isForcedCut("STOCK_SHORT_SELL")).toBe(false);
    expect(isForcedCut("STOCK_COVER")).toBe(false);
  });
});

describe("encargos do mês numa linha por ativo", () => {
  it("o aluguel pago diz o ativo, o mês por extenso e os pregões", () => {
    const rent = row({ event_type: "SHORT_RENTAL_PAID", sessions: 22, quantity: null, delta: "-88.00" });
    expect(statementDescription(rent, quantity)).toBe("Aluguel das ações vendidas de PETR4 em dezembro · 22 pregões");
  });

  it("o aluguel recebido e o juro da margem têm a linha própria deles", () => {
    const income = row({ event_type: "SHORT_RENTAL_INCOME", date: "2026-04-30", sessions: 21, quantity: null });
    const interest = row({ event_type: "MARGIN_INTEREST", sessions: 22, quantity: null });
    expect(statementDescription(income, quantity)).toBe("Aluguel recebido de PETR4 em abril · 21 pregões");
    expect(statementDescription(interest, quantity)).toBe("Juro da margem de PETR4 em dezembro · 22 pregões");
  });

  it("o resgate automático do mês não diz ativo, e o do imposto continua avulso", () => {
    const monthlyRedeem = row({ event_type: "FIXED_INCOME_AUTO_REDEEM", sessions: 2, ticker: null, quantity: null });
    const taxRedeem = row({ event_type: "FIXED_INCOME_AUTO_REDEEM", sessions: null, ticker: null, quantity: null });
    expect(statementDescription(monthlyRedeem, quantity)).toBe("Resgate automático em dezembro · 2 pregões");
    expect(statementDescription(taxRedeem, quantity)).toBe("Resgate automático para cobrir o caixa");
  });
});

describe("uma faixa de data só depois de rolar várias páginas", () => {
  it("a data repartida entre o fim de uma página e o começo da seguinte vira um grupo só", () => {
    const firstPage = [row({ id: 9, date: "2026-12-30" }), row({ id: 8, date: "2026-12-29" })];
    const secondPage = [
      row({ id: 7, date: "2026-12-29" }),
      row({ id: 6, date: "2026-12-29" }),
      row({ id: 5, date: "2026-12-28" }),
    ];
    const thirdPage = [row({ id: 4, date: "2026-12-28" }), row({ id: 3, date: "2026-12-27" })];

    const days = groupByDay([firstPage, secondPage, thirdPage].flat());

    expect(days.map((day) => [day.date, day.rows.map((line) => line.id)])).toEqual([
      ["2026-12-30", [9]],
      ["2026-12-29", [8, 7, 6]],
      ["2026-12-28", [5, 4]],
      ["2026-12-27", [3]],
    ]);
  });
});
