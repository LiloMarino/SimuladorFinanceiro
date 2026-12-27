import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import type { CompanyRanking as CompanyRankingData } from "@/types";
import { CompanyRanking } from "./company-ranking";

const ranking: CompanyRankingData = {
  sectors: [
    {
      sector: "RETAIL",
      rows: [
        { position: 1, company_id: null, name: "Magazine Pitanga", share: "0.433", is_mine: false },
        { position: 2, company_id: null, name: "Rede Jacarandá", share: "0.318", is_mine: false },
        { position: 3, company_id: null, name: "Empório Aroeira", share: "0.212", is_mine: false },
        { position: 4, company_id: 3, name: "Lojas Ipê", share: "0.037", is_mine: true },
      ],
    },
    {
      sector: "INDUSTRY",
      rows: [{ position: 1, company_id: 4, name: "Aço Serra", share: "1", is_mine: false }],
    },
  ],
};

const render = () =>
  renderToStaticMarkup(
    <MemoryRouter>
      <CompanyRanking ranking={ranking} />
    </MemoryRouter>,
  );

describe("ranking dos setores", () => {
  it("traz um quadro por setor com a posição e a fatia", () => {
    const html = render();

    expect(html).toContain("Varejo");
    expect(html).toContain("Indústria");
    expect(html).toContain("4º");
    expect(html).toContain("3,7%");
  });

  it("marca a empresa de quem vê e os concorrentes do computador", () => {
    const html = render();

    expect(html).toContain("Lojas Ipê (sua)");
    expect(html.match(/>computador</g)).toHaveLength(3);
  });
});
