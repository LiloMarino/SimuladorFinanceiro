import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import type { FixedIncomeListing } from "@/types";
import { OfferRow } from "./offer-row";

const offer: FixedIncomeListing = {
  asset_uuid: "0b9d6f0e-6a53-5f55-a1b6-1c1f6a0f8a11",
  name: "CDB da casa 3 anos",
  issuer: "Banco da casa",
  investment_type: "CDB",
  rate_index: "Prefixado",
  interest_rate: "0.1245",
  maturity_date: "2033-11-01",
  daily_liquidity: false,
  tax_exempt: false,
  income_tax_rate_at_start: "0.225",
  income_tax_rate_at_maturity: "0.15",
  risk_premium: null,
  index_rate: "0",
  effective_annual_rate: "0.1245",
  offered_until: "2030-11-30",
  player_cap: "8000.00",
  fx_rate: null,
  fx_iof_rate: null,
  profession_offer: true,
  bank_id: null,
  available: null,
  in_catalog: true,
  fgc_covered: true,
  credit_grade: null,
  ticker: null,
  min_amount: null,
  defaulted_on: null,
  held_value: null,
};

function render(value: FixedIncomeListing) {
  return renderToStaticMarkup(
    <MemoryRouter>
      <table>
        <tbody>
          <OfferRow offer={value} showRate showHeld={false} today="2030-11-01" />
        </tbody>
      </table>
    </MemoryRouter>,
  );
}

describe("OfferRow", () => {
  it("marca com o selo da profissão o CDB que só o Bancário recebe", () => {
    expect(render(offer)).toContain("Da sua profissão");
  });

  it("mostra a alíquota do resgate imediato e a do vencimento", () => {
    expect(render(offer)).toContain("22,5% → 15,0%");
  });

  it("mostra uma alíquota só quando ela não muda com o prazo", () => {
    const flat = render({ ...offer, income_tax_rate_at_start: "0.18", income_tax_rate_at_maturity: "0.18" });

    expect(flat).toContain("18,0%");
    expect(flat).not.toContain("→");
  });

  it("não põe o selo na oferta do catálogo público", () => {
    expect(render({ ...offer, name: "CDB 110% CDI", profession_offer: false })).not.toContain("Da sua profissão");
  });
});
