import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import type { AssetClass, OrderPreview } from "@/types";
import { TaxEstimate } from "./order-tax-estimate";

const sale: OrderPreview = {
  price: "30",
  quantity: "1000",
  total: "30000.00",
  cash_before: "0",
  cash_after: "30000.00",
  max_quantity: "1000",
  max_short_quantity: null,
  held: "1000",
  reserved: "0",
  lent: "0",
  held_after: "0",
  networth_share_after: "0",
  profit: "4000",
  tax: "600.00",
  tax_parts: [{ rate: "0.15", profit: "4000" }],
  tax_free_cause: null,
  month_sales_before: "0",
  month_sales_after: "30000.00",
  exemption_limit: "20000",
  tax_due_date: "2024-04-30",
  sovereign: null,
  leverage: null,
  fund_leverage: null,
};

/** O texto da estimativa, sem as marcas e com o espaço comum no lugar do inseparável. */
function text(overrides: Partial<OrderPreview> = {}, assetClass: AssetClass = "STOCK") {
  return renderToStaticMarkup(
    <MemoryRouter>
      <TaxEstimate preview={{ ...sale, ...overrides }} assetClass={assetClass} />
    </MemoryRouter>,
  )
    .replace(/<[^>]+>/g, "")
    .replace(/\s+/g, " ");
}

describe("TaxEstimate", () => {
  it("diz o lucro que passa a pagar na alíquota recebida", () => {
    expect(text()).toContain("acima dos R$ 20.000,00 isentos. R$ 4.000,00 de lucro do mês passam a pagar 15%");
  });

  it("na primeira venda do mês diz só o que ela soma", () => {
    const first = text({}, "CRYPTO");

    expect(first).toContain("Esta venda soma R$ 30.000,00 em cripto no mês, acima dos R$ 20.000,00 isentos.");
    expect(first).not.toContain("já vendeu");
  });

  it("com venda anterior no mês diz o que já foi vendido", () => {
    expect(text({ month_sales_before: "5000.00" })).toContain(
      "você já vendeu R$ 5.000,00 em ações; com esta venda vai a R$ 30.000,00, acima dos R$ 20.000,00 isentos.",
    );
  });

  it("explica o lucro na tela que o imposto vê como day trade no prejuízo", () => {
    const dayTrade = text({ tax: "0.00", tax_parts: [], tax_free_cause: "day_trade_loss" });

    expect(dayTrade).toContain(
      "Para o imposto, você está vendendo o que comprou hoje, por menos do que pagou: não há lucro a taxar.",
    );
  });

  it("separa o lucro de cada alíquota", () => {
    const tax_parts = [
      { rate: "0.20", profit: "500" },
      { rate: "0.15", profit: "700" },
    ];

    expect(text({ tax: "205.00", tax_parts })).toContain("R$ 500,00 a 20% e R$ 700,00 a 15%, cobrado em 30/04/2024.");
  });

  it("fala só do imposto quando ele não se divide por alíquota", () => {
    expect(text({ tax: "190.00", tax_parts: [] })).toContain("Esta venda acrescenta R$ 190,00 ao imposto do mês");
    expect(text({ tax: "-150.00", tax_parts: [] })).toContain("Esta venda reduz em R$ 150,00 o imposto do mês.");
  });

  it("não fala de isenção na classe que não tem uma", () => {
    const fund = text(
      {
        tax: "0.00",
        tax_parts: [],
        tax_free_cause: "loss",
        exemption_limit: null,
        month_sales_before: null,
        month_sales_after: null,
      },
      "FII",
    );

    expect(fund).toContain("Um prejuízo anterior cobre o lucro: não há imposto.");
    expect(fund).not.toContain("isentos");
  });

  it("não fala em valor isento com a isenção zerada", () => {
    expect(text({ exemption_limit: "0" })).not.toContain("isentos");
  });

  it("diz que a venda dentro do teto não paga", () => {
    const within = text({
      tax: "0.00",
      tax_parts: [],
      tax_free_cause: "exempt_sales",
      month_sales_after: "3000.00",
    });

    expect(within).toContain("As vendas de ações do mês ficam em R$ 3.000,00, dentro dos R$ 20.000,00 isentos");
  });
});
