import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { CompanyDebt, CompanyPanel, CompanyShares } from "@/types";
import { CompanyVisitor } from "../components/company-visitor";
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

const render = (data: CompanyPanel, tab: string, seed: Seed = {}, blockedUntil: string | null = null) => {
  queryClient.setQueryData(companyKeys.shares(data.company_id), seed.shares ?? shares);
  queryClient.setQueryData(companyKeys.debt(data.company_id), seed.debt ?? debt);
  return renderToStaticMarkup(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[`/companies/3?tab=${tab}`]}>
        <CompanyDetailsContent panel={data} playerId={OWNER_ID} blockedUntil={blockedUntil} />
      </MemoryRouter>
    </QueryClientProvider>,
  );
};

/** A abertura do botão com o rótulo pedido, onde fica o `disabled`. */
const buttonTag = (html: string, label: string) =>
  html.slice(0, html.indexOf(label)).split("<button").at(-1)?.split(">")[0] ?? "";

describe("aba Ações do dono", () => {
  it("antes da bolsa, abre o capital e mostra a dívida ao lado dos sócios", () => {
    const html = render(panel, "shares");

    expect(html).toContain("Dívida ou sócios");
    expect(html).toContain("Paga CDI + 2,50% ao ano, pela nota de hoje.");
    expect(html).toContain("Começa abrindo o capital");
    expect(buttonTag(html, "Abrir o capital</button>")).not.toContain("disabled=");
    expect(html).toContain("Você tem 1.000 ações (100,0%)");
  });

  it("com a oferta aberta, a escolha dos sócios espera a oferta fechar", () => {
    const html = render(panel, "shares", {
      shares: { ...shares, listed_on: "2015-04-01", offer_quotas: "500", offer_sold: "100", offer_price: "108.23" },
    });

    expect(html).toContain("Encerrar a oferta");
    expect(buttonTag(html, "Emitir ações</button>")).toContain("disabled");
  });
});

describe("aba Dívida do dono", () => {
  it("mostra a nota, quanto deve, o limite e as emissões", () => {
    const html = render(panel, "debt");

    expect(html).toContain("BBB");
    expect(html).toContain("R$\u00a050.000,00");
    expect(html).toContain("R$\u00a0200.000,00");
    expect(html).toContain("R$\u00a0150.000,00");
    expect(html).toContain("01/02/2018");
    expect(buttonTag(html, "Emitir debêntures</button>")).not.toContain("disabled=");
  });

  it("no limite, a emissão fica travada com o motivo", () => {
    const html = render(panel, "debt", { debt: { ...debt, debt: "200000.00", available: "0.00" } });

    expect(buttonTag(html, "Emitir debêntures</button>")).toContain("disabled");
  });

  it("sem emissão, diz que a empresa ainda não emitiu", () => {
    const html = render(panel, "debt", { debt: { ...debt, debt: "0.00", issuances: [] } });

    expect(html).toContain("A empresa ainda não emitiu debêntures.");
  });
});

describe("empresa quebrada vista pelo dono", () => {
  const broken: CompanyPanel = { ...panel, broken_on: "2015-06-30", balance: { ...panel.balance, debt: "50000.00" } };

  it("conta o que aconteceu, o que fica com os credores e quando dá para fundar outra", () => {
    const html = render(broken, "overview", {}, "2015-12-31");

    expect(html).toContain("A empresa quebrou em 30/06/2015.");
    expect(html).toContain("R$\u00a050.000,00");
    expect(html).toContain("Os credores recebem o que a venda do estoque e das fábricas render");
    expect(html).toContain("Você poderá fundar outra empresa depois de 31/12/2015.");
  });

  it("passado o bloqueio, leva a fundar outra", () => {
    const html = render(broken, "overview", {}, null);

    expect(html).toContain("Fundar outra empresa");
  });

  it("as decisões de dívida e de ações ficam travadas", () => {
    expect(buttonTag(render(broken, "debt"), "Emitir debêntures</button>")).toContain("disabled");
    expect(buttonTag(render(broken, "shares"), "Abrir o capital</button>")).toContain("disabled");
  });
});

describe("empresa quebrada vista por um credor", () => {
  const other = { ...room.companies[1]!, listed: false, broken_on: "2015-06-30" };
  const renderVisitor = () =>
    renderToStaticMarkup(
      <QueryClientProvider client={queryClient}>
        <MemoryRouter>
          <CompanyVisitor company={other} sector={null} playerId={OWNER_ID} />
        </MemoryRouter>
      </QueryClientProvider>,
    );

  it("mostra quanto a empresa devia a ele e até quando a liquidação paga", () => {
    queryClient.setQueryData(companyKeys.claims(), { offers: [], holdings: [], claims: [claim] });
    const html = renderVisitor();

    expect(html).toContain("A empresa quebrou em 30/06/2015.");
    expect(html).toContain("A empresa devia R$\u00a010.000,00 a você.");
    expect(html).toContain("30/06/2016");
  });

  it("depois do pagamento, mostra quanto recebeu", () => {
    queryClient.setQueryData(companyKeys.claims(), {
      offers: [],
      holdings: [],
      claims: [{ ...claim, paid: "4000.00" }],
    });
    expect(renderVisitor()).toContain("A liquidação pagou R$\u00a04.000,00, 40% do que ela devia.");
  });

  it("quem não tinha debênture vê só a quebra", () => {
    queryClient.setQueryData(companyKeys.claims(), { offers: [], holdings: [], claims: [] });
    expect(renderVisitor()).not.toContain("a você");
  });
});
