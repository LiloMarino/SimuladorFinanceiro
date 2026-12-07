import { describe, expect, it } from "vitest";
import type { CashflowEventType, StatementRow } from "@/types";
import {
  checkState,
  isForcedCut,
  noCashNote,
  statementDescription,
  statementGroups,
  toggleTypes,
  typeGroup,
} from "./statement-types";

const quantity = (value: string) => value.replace(".", ",");

function row(overrides: Partial<StatementRow>): StatementRow {
  return {
    id: 1,
    date: "2026-03-15",
    event_type: "STOCK_BUY",
    amount: "100.00",
    delta: "-100.00",
    balance_after: "900.00",
    ticker: "PETR4",
    asset_class: "STOCK",
    quantity: "100",
    detail: null,
    sessions: null,
    ...overrides,
  };
}

describe("statementDescription", () => {
  it("diz a quantidade negociada na compra e na venda", () => {
    expect(statementDescription(row({}), quantity)).toBe("Compra de 100 ações");
    expect(statementDescription(row({ event_type: "STOCK_SELL", quantity: "50" }), quantity)).toBe("Venda de 50 ações");
  });

  it("diz venda a descoberto e recompra, no grupo de negociação", () => {
    expect(statementDescription(row({ event_type: "STOCK_SHORT_SELL", quantity: "40000" }), quantity)).toBe(
      "Venda a descoberto de 40000 ações",
    );
    expect(statementDescription(row({ event_type: "STOCK_COVER", quantity: "1" }), quantity)).toBe(
      "Recompra de 1 ação",
    );
    expect(typeGroup("STOCK_SHORT_SELL")).toBe("TRADING");
    expect(typeGroup("STOCK_COVER")).toBe("TRADING");
  });

  it("a linha mensal diz o ativo, o mês por extenso e os pregões", () => {
    const monthly = row({ event_type: "SHORT_RENTAL_INCOME", date: "2026-04-30", sessions: 21, quantity: null });
    expect(statementDescription(monthly, quantity)).toBe("Aluguel recebido de PETR4 em abril · 21 pregões");
    expect(statementDescription({ ...monthly, sessions: 1 }, quantity)).toBe(
      "Aluguel recebido de PETR4 em abril · 1 pregão",
    );
  });

  it("a linha mensal sem ativo, como o resgate automático, não diz de qual", () => {
    const redeem = row({ event_type: "FIXED_INCOME_AUTO_REDEEM", date: "2026-04-30", sessions: 18, ticker: null });
    expect(statementDescription(redeem, quantity)).toBe("Resgate automático em abril · 18 pregões");
  });

  it("usa cotas para fundo e FII, e a forma singular para uma só", () => {
    expect(statementDescription(row({ asset_class: "FUND", quantity: "10" }), quantity)).toBe("Compra de 10 cotas");
    expect(statementDescription(row({ asset_class: "FII", quantity: "1" }), quantity)).toBe("Compra de 1 cota");
  });

  it("cai no rótulo do tipo quando o lançamento não traz quantidade", () => {
    expect(statementDescription(row({ quantity: null }), quantity)).toBe("Compra");
    expect(statementDescription(row({ event_type: "SALARY", ticker: null }), quantity)).toBe("Salário");
  });

  it("junta o nome do imprevisto", () => {
    expect(statementDescription(row({ event_type: "UNEXPECTED_EXPENSE", detail: "Carro quebrou" }), quantity)).toBe(
      "Imprevisto: Carro quebrou",
    );
  });

  it("chama os lançamentos antigos de depósito e saque de Movimentação", () => {
    expect(statementDescription(row({ event_type: "DEPOSIT" }), quantity)).toBe("Movimentação");
    expect(statementDescription(row({ event_type: "WITHDRAW" }), quantity)).toBe("Movimentação");
    expect(typeGroup("DEPOSIT")).toBe("OTHER");
  });
});

describe("noCashNote", () => {
  it("avisa que o lançamento de sinal zero não mexeu no caixa", () => {
    const note = noCashNote(row({ event_type: "LEVERAGE_FI_UNBLOCK", delta: "0" }));
    expect(note).toContain("Sem efeito no caixa");
  });

  it("não escreve nota nas linhas que mexeram no caixa", () => {
    expect(noCashNote(row({}))).toBeNull();
  });
});

describe("isForcedCut", () => {
  it("marca só a compra e a venda do corte forçado", () => {
    expect(isForcedCut("STOCK_BUY_FORCED")).toBe(true);
    expect(isForcedCut("STOCK_SELL_FORCED")).toBe(true);
    expect(isForcedCut("STOCK_BUY")).toBe(false);
  });
});

describe("statementGroups", () => {
  it("abre Negociação em compras, vendas e reservas, e só com o que a carteira tem", () => {
    const groups = statementGroups(["STOCK_BUY", "STOCK_BUY_FORCED", "STOCK_SELL", "ORDER_RESERVE", "SALARY"]);
    expect(groups.map((group) => group.label)).toEqual(["Negociação", "Vida"]);
    const trading = groups[0]!;
    expect(trading.subtypes.map((subtype) => subtype.label)).toEqual(["Compras", "Vendas", "Reservas"]);
    expect(trading.subtypes[0]!.types).toEqual(["STOCK_BUY", "STOCK_BUY_FORCED"]);
  });

  it("a recompra entra em Compras e a venda a descoberto em Vendas", () => {
    const trading = statementGroups(["STOCK_BUY", "STOCK_COVER", "STOCK_SELL", "STOCK_SHORT_SELL"])[0]!;
    expect(trading.subtypes).toEqual([
      { label: "Compras", types: ["STOCK_BUY", "STOCK_COVER"] },
      { label: "Vendas", types: ["STOCK_SELL", "STOCK_SHORT_SELL"] },
    ]);
  });

  it("junta depósito e saque antigos num subtipo só", () => {
    const other = statementGroups(["DEPOSIT", "WITHDRAW"])[0]!;
    expect(other.label).toBe("Outros");
    expect(other.subtypes).toEqual([{ label: "Movimentação", types: ["DEPOSIT", "WITHDRAW"] }]);
  });
});

describe("estado do grupo", () => {
  const types: CashflowEventType[] = ["STOCK_BUY", "STOCK_SELL", "ORDER_RESERVE"];

  it("fica parcial quando só parte dos subtipos está marcada", () => {
    expect(checkState([], types)).toBe("unchecked");
    expect(checkState(["STOCK_BUY"], types)).toBe("partial");
    expect(checkState(types, types)).toBe("checked");
  });

  it("clicar marca tudo; clicar no grupo marcado desmarca tudo", () => {
    expect(toggleTypes(["STOCK_BUY"], types)).toEqual(["STOCK_BUY", "STOCK_SELL", "ORDER_RESERVE"]);
    expect(toggleTypes(types, types)).toEqual([]);
  });

  it("desmarcar o grupo preserva os tipos de fora dele", () => {
    expect(toggleTypes([...types, "SALARY"], types)).toEqual(["SALARY"]);
  });
});
