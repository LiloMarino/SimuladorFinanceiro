import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import type { ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { bankKeys } from "@/shared/hooks/bank-keys";
import type { BankShares } from "@/types";
import { VisitorActionsTab } from "../components/tabs/actions-tab";
import { AssemblyTab } from "../components/tabs/assembly-tab";
import { HoldersTab } from "../components/tabs/holders-tab";
import { OwnerActions } from "../components/shares/share-actions";

vi.mock("@/shared/hooks/useRealtime", () => ({ useRealtime: () => {} }));
vi.mock("@/shared/hooks/useAuth", () => ({ useAuth: () => ({ user: { nickname: "Ana" } }) }));

const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
afterEach(() => queryClient.clear());

const OWNER_ID = 7;
const SHAREHOLDER_ID = 9;

const unlisted: BankShares = {
  id: 1,
  ticker: "BNCA3",
  name: "Banco Aurora",
  owner_player_id: OWNER_ID,
  owner: "Ana",
  frozen_until: null,
  quotas: "1000",
  nav: "100.00",
  price: null,
  reference_price: null,
  contribution_price: "100.00",
  contribution_step: "0.00",
  roe: null,
  roe_months: 2,
  selic: "0.1225",
  premium: "0",
  rules: {
    offer_sessions: 10,
    preference_sessions: 5,
    leftover_sessions: 5,
    assembly_sessions: 5,
    invite_sessions: 5,
    premium_factor: "2",
    premium_limit: "0.5",
    premium_min_months: 6,
  },
  holders: [{ kind: "player", player_id: OWNER_ID, nickname: "Ana", color: null, quotas: "1000", share: "1" }],
  my_quotas: "1000",
  listed_on: null,
  offer_quotas: null,
  offer_sold: null,
  offer_price: null,
  offer_raised: null,
  offer_session: null,
  offer_ends_on: null,
  offer_closed_on: null,
  offer_buyers: null,
  issuance: null,
  buyback: null,
  buyback_room: "0.00",
  investor_money: {
    total: "500000.00",
    free: "500000.00",
    offer_quotas_covered: null,
    groups: [],
    bank_shares: false,
    company_shares: false,
  },
  assembly: {
    options: [],
    convene_quotas: "0",
    my_quotas: "1000",
    blocked_founding_until: null,
    current: [],
    history: [],
  },
  basel: "0.16",
  minimum_basel: "0.105",
  credit_paused: false,
};

const listed: BankShares = {
  ...unlisted,
  listed_on: "2015-04-01",
  offer_closed_on: "2015-04-10",
  offer_quotas: "500",
  offer_sold: "500",
  offer_price: "100.00",
  price: "110.00",
  reference_price: "108.00",
  quotas: "1500",
  buyback_room: "5000.00",
  holders: [
    { kind: "player", player_id: OWNER_ID, nickname: "Ana", color: null, quotas: "1000", share: "0.6667" },
    { kind: "player", player_id: SHAREHOLDER_ID, nickname: "Caio", color: null, quotas: "500", share: "0.3333" },
  ],
};

type Current = BankShares["assembly"]["current"][number];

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

const withAssembly = (assembly: Partial<BankShares["assembly"]>): BankShares => ({
  ...listed,
  my_quotas: "500",
  assembly: { ...unlisted.assembly, convene_quotas: "150", my_quotas: "500", ...assembly },
});

const render = (data: BankShares, node: ReactNode) => {
  queryClient.setQueryData(bankKeys.shares(data.id), data);
  return renderToStaticMarkup(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>{node}</MemoryRouter>
    </QueryClientProvider>,
  );
};

const owner = (data: BankShares) => render(data, <OwnerActions shares={data} onOpen={() => {}} lead={null} />);
const visitor = (data: BankShares) => render(data, <VisitorActionsTab bankId={data.id} onTab={() => {}} />);
const holders = (data: BankShares, playerId: number) =>
  render(data, <HoldersTab bankId={data.id} playerId={playerId} />);
const assembly = (data: BankShares, playerId: number) =>
  render(data, <AssemblyTab bankId={data.id} playerId={playerId} />);

/** A abertura do botão com o rótulo pedido, onde fica o `disabled`. */
const buttonTag = (html: string, label: string) =>
  html.slice(0, html.indexOf(label)).split("<button").at(-1)?.split(">")[0] ?? "";

describe("ações do banco antes da bolsa", () => {
  it("o dono abre o capital, e emitir e recomprar esperam por isso", () => {
    const html = owner(unlisted);

    expect(html).toContain("e a Basileia sobe.");
    expect(buttonTag(html, "Abrir o capital</button>")).not.toContain("disabled=");
    expect(buttonTag(html, "Emitir ações</button>")).toContain("disabled");
    expect(html).toContain("Só depois de abrir o capital");
    expect(html).not.toContain("A ação chega à bolsa");
  });

  it("não há assembleia", () => {
    expect(assembly(unlisted, OWNER_ID)).toContain("A assembleia só existe depois que o banco abre o capital.");
  });
});

describe("ações do banco na bolsa", () => {
  it("o dono emite mesmo abaixo da Basileia e recompra com o caixa dele", () => {
    const html = owner(listed);

    expect(html).toContain("Vale também com a Basileia abaixo do mínimo.");
    expect(html).toContain("O banco compra as próprias ações com o caixa dele. Hoje ele pode gastar até");
    expect(buttonTag(html, "Recomprar</button>")).not.toContain("disabled=");
  });

  it("sem folga, a recompra diz o que fazer", () => {
    expect(owner({ ...listed, buyback_room: "0.00" })).toContain("O dinheiro do banco está emprestado.");
  });

  it("quem governa vê o motivo nas ações", () => {
    expect(owner({ ...listed, frozen_until: "2015-12-31" })).toContain(
      "Você governa o país. As decisões voltam em 01/01/2016.",
    );
  });

  it("o acionista vê a parte dele e aparece marcado na lista", () => {
    const data = { ...listed, my_quotas: "500" };

    expect(visitor(data)).toContain("Você tem 500 ações (33,3%)");
    expect(holders(data, SHAREHOLDER_ID)).toContain("Caio (você)");
    expect(holders(data, OWNER_ID)).toContain("Ana (você)");
  });

  it("quem não tem ações entra como investidor", () => {
    const html = visitor({ ...listed, my_quotas: "0" });

    expect(html).toContain("Como investidor");
    expect(html).toContain("Você ainda não tem ações do Banco Aurora");
  });
});

describe("assembleia do banco", () => {
  it("aberta, o acionista vota e o dono tem a recompra como defesa", () => {
    const data = withAssembly({ current: [voting] });

    expect(assembly(data, SHAREHOLDER_ID)).toContain("O comando do banco passa a Caio.");
    expect(assembly(data, OWNER_ID)).toContain("Há uma assembleia para tirar você do comando");
    expect(assembly(data, OWNER_ID)).toContain("Você conta contra com as suas ações.");
  });

  it("convidado, o indicado aceita ou recusa", () => {
    const invite: Current = { ...voting, status: "INVITED", tally: null };

    expect(assembly(withAssembly({ current: [invite] }), SHAREHOLDER_ID)).toContain("Aceitar</button>");
  });

  it("livre, a convocação diz o que passa ao indicado", () => {
    const html = assembly(
      withAssembly({
        options: [{ agenda: "REPLACE_MANAGER", can_convene: true, block: null, next_allowed_on: null }],
      }),
      SHAREHOLDER_ID,
    );

    expect(html).toContain("O indicado assume o crédito, a captação, os dividendos, o aporte, a emissão e a recompra.");
    expect(buttonTag(html, "Convocar</button>")).not.toContain("disabled=");
  });

  it("bloqueada por falta de ações, diz quanto exige", () => {
    const html = assembly(
      withAssembly({
        options: [{ agenda: "REPLACE_MANAGER", can_convene: false, block: "share", next_allowed_on: null }],
      }),
      SHAREHOLDER_ID,
    );

    expect(html).toContain("Convocar exige 150 ações (10% do banco) e você tem 500.");
    expect(buttonTag(html, "Convocar</button>")).toContain("disabled");
  });
});
