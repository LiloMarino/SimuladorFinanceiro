import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { OfferRow } from "../components/offer-row";
import { NO_FILTERS, type OfferFilters } from "../lib/offer-filters";
import { CDB_LISTING, ENERGY_LISTING, OLD_HELD_LISTING } from "../test/fixtures";
import { Listing } from "./fixed-income";

const room = vi.hoisted(() => ({ navigate: vi.fn() }));

vi.mock("react-router-dom", async (original) => ({
  ...(await original<typeof import("react-router-dom")>()),
  useNavigate: () => room.navigate,
}));

const client = new QueryClient();
afterEach(() => client.clear());

const OFFERS = [CDB_LISTING, ENERGY_LISTING, OLD_HELD_LISTING];

const render = (filters: Partial<OfferFilters> = {}) =>
  renderToStaticMarkup(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <Listing
          offers={OFFERS}
          filters={{ ...NO_FILTERS, ...filters }}
          onChange={() => {}}
          showRate
          today="2024-03-01"
        />
      </MemoryRouter>
    </QueryClientProvider>,
  ).replaceAll("\u00a0", " ");

describe("lista de renda fixa", () => {
  it("junta CDB e debênture da vitrine, da maior taxa equivalente para a menor, com o aviso do FGC", () => {
    const html = render();

    expect(html.indexOf("Banco Cometa")).toBeLessThan(html.indexOf("Taesa"));
    expect(html).toContain("Debênture não tem FGC.");
    expect(html).toContain('aria-label="Nota AA"');
    expect(html).toContain("IPCA + 6,34%");
    expect(html).toContain("Incentivada");
    expect(html).not.toContain("Banco Antigo");
    expect(html).not.toContain("Vale hoje");
  });

  it("Na carteira mostra o que o jogador tem, inclusive o que saiu do catálogo, com o valor de hoje", () => {
    const html = render({ onlyHeld: true });

    expect(html).toContain("Banco Antigo");
    expect(html).toContain("saiu do catálogo");
    expect(html).toContain("Vale hoje");
    expect(html).toContain("R$ 5.231,40");
    expect(html).not.toContain("Banco Cometa");
  });

  it("os filtros de tipo, índice e proteção recortam a lista", () => {
    const cdb = render({ type: "CDB" });
    expect(cdb).toContain("Banco Cometa");
    expect(cdb).not.toContain("Taesa");
    expect(cdb).not.toContain("Debênture não tem FGC.");

    const inflation = render({ indexes: ["IPCA"] });
    expect(inflation).toContain("Taesa");
    expect(inflation).not.toContain("Banco Cometa");

    const insured = render({ perks: ["fgc"] });
    expect(insured).toContain("Banco Cometa");
    expect(insured).not.toContain("Taesa");

    expect(render({ search: "taee11" })).toContain("Taesa");
    expect(render({ search: "nada disso" })).toContain("Nenhum título com esse filtro");
  });

  it("a linha inteira abre a página do título", () => {
    const row = OfferRow({ offer: ENERGY_LISTING, showRate: true, showHeld: false, today: "2024-03-01" });

    (row.props as { onActivate: () => void }).onActivate();

    expect(room.navigate).toHaveBeenCalledWith(`/fixed-income/${ENERGY_LISTING.asset_uuid}`);
  });
});
