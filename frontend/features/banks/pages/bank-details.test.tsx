import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { BankPanel } from "@/types";
import { BankDetailsContent } from "./bank-details";

vi.mock("@/shared/hooks/useRealtime", () => ({ useRealtime: () => {} }));
vi.mock("@/shared/hooks/usePageLabel", () => ({ default: () => ({ label: "" }) }));
vi.mock("@/shared/hooks/queries/usePortfolio", () => ({ usePortfolio: () => ({ data: undefined }) }));

const queryClient = new QueryClient();
afterEach(() => queryClient.clear());

const panel: BankPanel = {
  id: 1,
  ticker: "BNCA3",
  name: "Banco Aurora",
  owner_player_id: 7,
  owner: "Ana",
  basel: "0.16",
  credit: "8000",
  capture: {},
  frozen_until: null,
  lends_to_players: false,
  player_discount: "0",
  plan: {
    capture: {},
    grades: { AAA: "1.0000" },
    lines: { PERSONAL: "1.0000" },
    target_basel: "0.1500",
    cash_reserve: "0.2000",
    payout: "0.5000",
    lend_to_players: false,
    player_discount: "0",
    player_reserve: "0.2500",
  },
  cash: "3000",
  free_cash: "1000",
  reserved_cash: "2000",
  credit_current: "7800",
  credit_overdue: "200",
  public_deposits: {},
  player_securities: {},
  securities: "0",
  tax: "10",
  equity: "2500",
  risk_assets: "8000",
  minimum_basel: "0.105",
  equity_above_minimum: "900",
  cells: [],
  products: [],
  issuances: [],
  month: {
    interest_income: "100",
    cash_interest: "0",
    operating_cost: "10",
    deposit_interest: "20",
    securities_interest: "0",
    losses: "5",
    lent: "0",
    raised: "0",
    withdrawn: "0",
  },
  month_result: "65",
  limit: "basel",
  critical_basel: "0.08",
  run_rate: "0",
  run_amount: "0",
  capital_to_minimum: "0",
  deadline: null,
  maturing_securities: "0",
  maturity_window_days: 30,
  player_loans: "0",
  debtors: [],
  player_loan_limit: "625",
  player_loan_room: "625",
  max_player_discount: "0.11",
  player_reserve_status: { cash: "0", missing: "0" },
  max_player_reserve: "0.5",
  player_reserve_step: "0.05",
};

const render = (data: BankPanel, tab: string) =>
  renderToStaticMarkup(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[`/banks/1?tab=${tab}`]}>
        <BankDetailsContent panel={data} />
      </MemoryRouter>
    </QueryClientProvider>,
  );

/** A abertura do botão com o rótulo pedido, onde fica o `disabled`. */
const buttonTag = (html: string, label: string) =>
  html.slice(0, html.indexOf(label)).split("<button").at(-1)?.split(">")[0] ?? "";

describe("painel do banco de quem governa", () => {
  const frozen = { ...panel, frozen_until: "2015-12-31" };

  it("avisa até quando o banco segue sozinho e quando as decisões voltam, com os números à vista", () => {
    const html = render(frozen, "overview");

    expect(html).toContain("o banco segue sozinho com o último plano até 31/12/2015.");
    expect(html).toContain("As decisões voltam em 01/01/2016.");
    expect(html).toContain("Patrimônio");
    expect(buttonTag(html, "Aportar dinheiro")).toContain("disabled");
  });

  it("desliga as alavancas", () => {
    expect(buttonTag(render(frozen, "credit"), "Salvar crédito")).toContain("disabled");
    expect(buttonTag(render(frozen, "result"), "Salvar retirada")).toContain("disabled");
  });

  it("fora do mandato o dono decide", () => {
    const html = render(panel, "overview");

    expect(html).not.toContain("segue sozinho");
    expect(buttonTag(html, "Aportar dinheiro")).not.toContain("disabled=");
  });
});

describe("painel do banco em corrida", () => {
  const running = {
    ...panel,
    basel: "0.07",
    run_rate: "0.05",
    run_amount: "150",
    capital_to_minimum: "280",
    deadline: "2016-03-31",
  };

  it("diz quanto sai por dia, quanto aportar e até que dia", () => {
    const html = render(running, "overview");

    expect(html).toContain("o público tira 5% por dia");
    expect(html).toContain("para voltar a 10,5%");
    expect(html).toContain("Volte a 8% até 31/03/2016");
  });

  it("com o aporte travado, diz o porquê no lugar de pedir o aporte", () => {
    const html = render({ ...running, frozen_until: "2015-12-31" }, "credit");

    expect(html).toContain("O aporte está travado");
    expect(html).not.toContain("para voltar a 10,5%");
  });

  it("acima do mínimo não há aviso", () => {
    expect(render(panel, "overview")).not.toContain("Corrida para sacar");
  });

  it("a captação mostra o caixa guardado para os títulos que vencem", () => {
    const html = render({ ...panel, maturing_securities: "1234" }, "capture");

    expect(html).toContain("vencem nos próximos 30 dias");
    expect(html).toContain("1.234,00");
  });
});
