import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import type { CreditOverview, LoanQuote } from "@/types";
import { OfferList } from "./lender-options";
import { LoanOfferCard } from "./loan-offer-card";

const quote = vi.hoisted(() => ({ data: undefined as unknown }));

vi.mock("../hooks/queries/useLoanQuote", () => ({ useLoanQuote: () => ({ data: quote.data }) }));
vi.mock("./payroll-offer", () => ({ PayrollOffer: () => null }));
vi.mock("./sign-impact", () => ({ SignImpact: () => null }));

const offer = (lender: string | null, extra: Partial<LoanQuote["offers"][number]> = {}) =>
  ({
    bank_id: lender === null ? null : lender.length,
    lender,
    annual_rate: lender === null ? "0.17" : "0.15",
    max_amount: "47000",
    total_paid: lender === null ? "57000" : "55000",
    unavailable: null,
    cheapest: lender !== null,
    ...extra,
  }) as LoanQuote["offers"][number];

const overview = {
  offer: { max_amount: "100000" },
  rating: { grade: "A", next_review: "2030-03-01" },
  portfolio_return_12m: null,
} as unknown as CreditOverview;

function render(payroll: boolean) {
  return renderToStaticMarkup(
    <LoanOfferCard overview={overview} spread="0.02" annualRate="0.15" currentDate="2030-01-02" payroll={payroll} />,
  );
}

describe("LoanOfferCard", () => {
  it("mostra a aba Consignado para o Servidor", () => {
    const html = render(true);
    expect(html).toContain("Consignado");
    expect(html).toContain("Da sua profissão");
  });

  it("não mostra a aba Consignado para as outras profissões", () => {
    const html = render(false);
    expect(html).not.toContain("Consignado");
    expect(html).toContain("Nota A");
  });

  it("já vem com a melhor oferta escolhida numa linha que compara as outras", () => {
    quote.data = { offers: [offer(null), offer("Banco Cometa")] };
    const html = render(false);
    quote.data = undefined;
    expect(html).toContain("Banco Cometa");
    expect(html).toContain("Mais barata");
    expect(html).toContain("comparar 2");
  });

  it("diz por que cada oferta que não dá para pegar fica de fora", () => {
    const offers = [
      offer(null),
      offer("Banco Lume", { max_amount: "0", unavailable: "Este banco não empresta à sua nota", cheapest: false }),
      offer("Banco Aurora", { unavailable: "Passa do que este banco empresta a uma pessoa só", cheapest: false }),
    ];
    const html = renderToStaticMarkup(<OfferList offers={offers} chosen={offers[0]!} onSelect={() => undefined} />);
    expect(html).toContain("Este banco não empresta à sua nota");
    expect(html).toContain("Passa do que este banco empresta a uma pessoa só");
  });
});
