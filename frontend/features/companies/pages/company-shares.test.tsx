import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { CompanyShares } from "@/types";
import { SharesTab } from "../components/tabs/shares-tab";
import { companyKeys } from "../hooks/company-keys";
import { OWNER_ID, room, shares } from "../lib/company.fixture";

vi.mock("@/shared/hooks/useRealtime", () => ({ useRealtime: () => {} }));
vi.mock("@/shared/hooks/useAuth", () => ({ useAuth: () => ({ user: { nickname: "Ana" } }) }));

const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
afterEach(() => queryClient.clear());

const SHAREHOLDER_ID = 9;

const listed: CompanyShares = {
  ...shares,
  listed_on: "2015-04-01",
  offer_closed_on: "2015-04-10",
  offer_quotas: "500",
  offer_sold: "500",
  offer_price: "108.23",
  price: "120.00",
  reference_price: "117.00",
  quotas: "1500",
  buyback_room: "5000.00",
  holders: [
    { kind: "player", player_id: OWNER_ID, nickname: "Ana", color: null, quotas: "1000", share: "0.6667" },
    { kind: "player", player_id: SHAREHOLDER_ID, nickname: "Caio", color: null, quotas: "500", share: "0.3333" },
  ],
};

type Current = CompanyShares["assembly"]["current"][number];

const voting: Current = {
  id: 5,
  agenda: "REPLACE_MANAGER",
  status: "VOTING",
  convener_player_id: SHAREHOLDER_ID,
  convener_nickname: "Caio",
  candidate_player_id: SHAREHOLDER_ID,
  candidate_nickname: "Caio",
  called_on: "2015-05-01",
  started_on: "2015-05-01",
  ends_on: "2015-05-08",
  session: 2,
  sessions: 5,
  tally: { in_favor: "500", against: "1000", abstention: "0", total: "1500", missing_to_win: "501" },
  voters: [],
  non_voting: "0",
  my_vote: null,
  can_vote: true,
};

const withAssembly = (assembly: Partial<CompanyShares["assembly"]>): CompanyShares => ({
  ...listed,
  my_quotas: "500",
  assembly: { ...shares.assembly, convene_quotas: "150", my_quotas: "500", ...assembly },
});

const render = (data: CompanyShares, playerId = OWNER_ID) => {
  queryClient.setQueryData(companyKeys.shares(data.id), data);
  queryClient.setQueryData(companyKeys.room(), room);
  return renderToStaticMarkup(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>
        <SharesTab companyId={data.id} playerId={playerId} />
      </MemoryRouter>
    </QueryClientProvider>,
  );
};

/** A abertura do botão com o rótulo pedido, onde fica o `disabled`. */
const buttonTag = (html: string, label: string) =>
  html.slice(0, html.indexOf(label)).split("<button").at(-1)?.split(">")[0] ?? "";

describe("ações da empresa antes da bolsa", () => {
  it("o dono abre o capital, e a linha do livro espera a ação chegar lá", () => {
    const html = render(shares);

    expect(html).toContain("Abrir o capital</button>");
    expect(html).toContain("A ação chega à bolsa quando o dono abre o capital");
    expect(html).not.toContain("Emitir ações</button>");
    expect(html).not.toContain("Como a assembleia troca o dono");
  });
});

describe("ações da empresa na bolsa", () => {
  it("o dono emite e recompra com o caixa dela", () => {
    const html = render(listed);

    expect(html).toContain("A empresa compra as próprias ações com o caixa dela. Hoje ela pode gastar até");
    expect(html).toContain("e a sobra abre a todos.</");
    expect(buttonTag(html, "Recomprar</button>")).not.toContain("disabled=");
  });

  it("sem folga, a recompra diz que o caixa não cobre", () => {
    expect(render({ ...listed, buyback_room: "0.00" })).toContain("Sem folga: o caixa da empresa não cobre a recompra");
  });

  it("o acionista vê a parte dele e o caminho até o livro", () => {
    const html = render({ ...listed, my_quotas: "500" }, SHAREHOLDER_ID);

    expect(html).toContain("Como acionista");
    expect(html).toContain("Você tem 500 ações (33,3%)");
    expect(html).not.toContain("Como dono");
    expect(html).not.toContain("(você)");
  });

  it("quem não tem ações entra como investidor", () => {
    const html = render({ ...listed, my_quotas: "0" }, 30);

    expect(html).toContain("Como investidor");
    expect(html).toContain("Você ainda não tem ações da Lojas Ipê");
  });
});

describe("assembleia da empresa", () => {
  it("aberta, o acionista vota e o dono tem a recompra como defesa", () => {
    const data = withAssembly({ current: [voting] });

    expect(render(data, SHAREHOLDER_ID)).toContain("O comando da empresa passa a Caio.");
    expect(render(data)).toContain("Há uma assembleia para tirar você do comando");
    expect(render(data)).toContain("Você conta contra com as suas ações.");
  });

  it("convidado, o indicado aceita ou recusa", () => {
    const invite: Current = { ...voting, status: "INVITED", tally: null };

    expect(render(withAssembly({ current: [invite] }), SHAREHOLDER_ID)).toContain("Aceitar</button>");
  });

  it("livre, a convocação diz o que passa ao indicado", () => {
    const html = render(
      withAssembly({
        options: [{ agenda: "REPLACE_MANAGER", can_convene: true, block: null, next_allowed_on: null }],
      }),
      SHAREHOLDER_ID,
    );

    expect(html).toContain("O indicado assume o plano, as fábricas, o aporte, a emissão e a recompra.");
    expect(buttonTag(html, "Convocar</button>")).not.toContain("disabled=");
  });

  it("bloqueada por falta de ações, diz quanto exige", () => {
    const html = render(
      withAssembly({
        options: [{ agenda: "REPLACE_MANAGER", can_convene: false, block: "share", next_allowed_on: null }],
      }),
      SHAREHOLDER_ID,
    );

    expect(html).toContain("Convocar exige 150 ações (10% da empresa) e você tem 500.");
    expect(buttonTag(html, "Convocar</button>")).toContain("disabled");
  });
});
