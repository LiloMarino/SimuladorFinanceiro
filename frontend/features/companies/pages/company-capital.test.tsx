import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { CompanyDebt, CompanyPanel, CompanyShares, CompanySummary, DebentureClaim } from "@/types";
import { CompanyBroken } from "../components/company-broken";
import { companyKeys } from "../hooks/company-keys";
import { claim, debt, OWNER_ID, panel, room, shares } from "../lib/company.fixture";
import { CompanyDetailsContent } from "./company-details";

vi.mock("@/shared/hooks/useRealtime", () => ({ useRealtime: () => {} }));
vi.mock("@/shared/hooks/usePageLabel", () => ({ default: () => ({ label: "" }) }));
vi.mock("@/shared/hooks/queries/usePortfolio", () => ({ usePortfolio: () => ({ data: undefined }) }));
vi.mock("@/shared/hooks/useAuth", () => ({ useAuth: () => ({ user: { nickname: "Ana" } }) }));

const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
afterEach(() => queryClient.clear());

type Seed = { shares?: CompanyShares; debt?: CompanyDebt };

const render = (data: CompanyPanel, tab: string, seed: Seed = {}) => {
  queryClient.setQueryData(companyKeys.shares(data.company_id), seed.shares ?? shares);
  queryClient.setQueryData(companyKeys.debt(data.company_id, ""), seed.debt ?? debt);
  return renderToStaticMarkup(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[`/companies/3?tab=${tab}`]}>
        <CompanyDetailsContent panel={data} playerId={OWNER_ID} />
      </MemoryRouter>
    </QueryClientProvider>,
  );
};

/** A abertura do botão com o rótulo pedido, onde fica o `disabled`. */
const buttonTag = (html: string, label: string) =>
  html.slice(0, html.indexOf(label)).split("<button").at(-1)?.split(">")[0] ?? "";

describe("o capital na empresa do dono", () => {
  it("antes da bolsa, abre o capital em Como dono e mostra a dívida ao lado dos sócios na Captação", () => {
    const actions = render(panel, "actions");

    expect(buttonTag(actions, "Abrir o capital</button>")).not.toContain("disabled=");
    expect(buttonTag(actions, "Emitir ações</button>")).toContain("disabled");
    expect(actions).toContain("Você tem 1.000 ações (100,0%)");

    const capture = render(panel, "capture");
    expect(capture).toContain("Dívida ou sócios");
    expect(capture).toContain("Paga CDI + 2,50% ao ano, pela nota de hoje.");
    expect(capture).toContain("Começa abrindo o capital");
    expect(buttonTag(capture, "Abrir o capital</button>")).not.toContain("disabled=");
  });

  it("com a oferta aberta, a escolha dos sócios espera a oferta fechar", () => {
    const seed = {
      shares: { ...shares, listed_on: "2015-04-01", offer_quotas: "500", offer_sold: "100", offer_price: "108.23" },
    };

    expect(render(panel, "actions", seed)).toContain("Encerrar a oferta");
    expect(buttonTag(render(panel, "actions", seed), "Emitir ações</button>")).toContain("disabled");
    expect(buttonTag(render(panel, "capture", seed), "Emitir ações</button>")).toContain("disabled");
  });
});

describe("aba Captação do dono", () => {
  it("mostra a nota, quanto deve, o limite e as emissões", () => {
    const html = render(panel, "capture");

    expect(html).toContain("BBB");
    expect(html).toContain("R$\u00a050.000,00");
    expect(html).toContain("R$\u00a0200.000,00");
    expect(html).toContain("R$\u00a0150.000,00");
    expect(html).toContain("01/02/2018");
    expect(buttonTag(html, "Emitir debêntures</button>")).not.toContain("disabled=");
  });

  it("no limite, a emissão fica travada com o motivo", () => {
    const html = render(panel, "capture", {
      debt: { ...debt, debt: "200000.00", available: "0.00", issue_block: "A empresa já deve o máximo." },
    });

    expect(html).toContain("A empresa já deve o máximo.");
    expect(buttonTag(html, "Emitir debêntures</button>")).toContain("disabled");
  });

  it("sem emissão, diz que a empresa ainda não emitiu", () => {
    const html = render(panel, "capture", { debt: { ...debt, debt: "0.00", issuances: [] } });

    expect(html).toContain("A empresa ainda não emitiu debêntures.");
  });
});

describe("empresa quebrada", () => {
  const liquidation = { cash: "17000.00", proceeds: "8000.00", owed: "50000.00", paid: "25000.00" };
  const own = { ...room.companies[0]!, listed: true, broken_on: "2015-06-30", liquidation };
  const other = { ...room.companies[1]!, broken_on: "2015-06-30", liquidation };
  const renderBroken = (company: CompanySummary, claims: DebentureClaim[] = [], blockedUntil: string | null = null) => {
    queryClient.setQueryData(companyKeys.claims(company.company_id), { offers: [], holdings: [], claims });
    return renderToStaticMarkup(
      <QueryClientProvider client={queryClient}>
        <MemoryRouter>
          <CompanyBroken company={company} blockedUntil={blockedUntil} />
        </MemoryRouter>
      </QueryClientProvider>,
    );
  };

  it("conta ao dono o acerto com os credores, os meses dela e quando dá para fundar outra", () => {
    const html = renderBroken(own, [], "2015-12-31");

    expect(html).toContain("A empresa quebrou em 30/06/2015.");
    expect(html).toContain("Os credores receberam R$\u00a025.000,00 de R$\u00a050.000,00, 50% do que ela devia.");
    expect(html).toContain("Meses fechados");
    expect(html).toContain("Você poderá fundar outra empresa depois de 31/12/2015.");
  });

  it("passado o bloqueio, leva a fundar outra", () => {
    expect(renderBroken(own)).toContain("Fundar outra empresa");
  });

  it("sem dívida, o que sobra da venda é dos donos das ações", () => {
    const html = renderBroken({ ...own, liquidation: { ...liquidation, owed: "0.00", paid: "0.00" } });

    expect(html).toContain("não havia credor a pagar");
    expect(html).toContain("R$\u00a025.000,00");
  });

  it("o credor vê quanto recebeu, sem os meses nem a fundação do dono", () => {
    const html = renderBroken(other, [{ ...claim, paid: "4000.00" }]);

    expect(html).toContain("A liquidação pagou R$\u00a04.000,00, 40% do que ela devia.");
    expect(html).not.toContain("Meses fechados");
    expect(html).not.toContain("Fundar outra empresa");
  });

  it("quem não tinha debênture vê só a quebra", () => {
    expect(renderBroken(other)).not.toContain("a você");
  });
});
