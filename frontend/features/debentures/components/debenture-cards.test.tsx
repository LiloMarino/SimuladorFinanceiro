import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import type { ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";
import {
  CLAIM_WITH_OFFER,
  DOWNGRADED_HOLDING,
  ENERGY_OFFER,
  GRADED_STOCK,
  PLAYER_COMPANY_CLAIM,
  VALE_OFFER,
} from "../test/fixtures";
import { DebentureClaimCard } from "./debenture-claim-card";
import { DebentureHoldingsCard } from "./debenture-holdings-card";
import { DebentureOffersCard } from "./debenture-offers-card";
import { StockGradeCard } from "./stock-grade-card";

const plain = (text: string) => text.replaceAll("\u00a0", " ");

const client = new QueryClient();
afterEach(() => client.clear());

// O real formatado separa "R$" do número com espaço que não quebra; o teste compara com espaço comum
const render = (node: ReactNode) =>
  plain(
    renderToStaticMarkup(
      <QueryClientProvider client={client}>
        <MemoryRouter>{node}</MemoryRouter>
      </QueryClientProvider>,
    ),
  );

const noop = () => {};

describe("debêntures à venda", () => {
  it("mostra empresa, nota, taxa, isenção e o que resta, com o aviso de que não há FGC", () => {
    const html = render(<DebentureOffersCard offers={[VALE_OFFER, ENERGY_OFFER]} today="2024-03-01" onInvest={noop} />);
    expect(html).toContain("Sem FGC");
    expect(html).toContain("Vale");
    expect(html).toContain("/variable-income/VALE3");
    expect(html).toContain("CDI + 1,5%");
    expect(html).toContain("IPCA + 6,34%");
    expect(html).toContain("Incentivada");
    expect(html).toContain("Isenta");
    expect(html).toContain("22,5% → 15,0%");
    expect(html).toContain('aria-label="Nota AA"');
    expect(html).toContain("em 3 anos");
  });

  it("sem oferta, diz quando as empresas emitem", () => {
    const html = render(<DebentureOffersCard offers={[]} today="2024-03-01" onInvest={noop} />);
    expect(html).toContain("Nenhuma debênture à venda agora");
    expect(html).toContain("virada do mês");
  });

  it("emissão esgotada trava o botão", () => {
    const html = render(
      <DebentureOffersCard offers={[{ ...VALE_OFFER, available: "0" }]} today="2024-03-01" onInvest={noop} />,
    );
    expect(html).toContain("Esgotada");
  });
});

describe("debêntures na carteira", () => {
  it("título desvalorizado mostra a nota da compra e a de hoje, a curva e a perda no preço do dia", () => {
    const html = render(<DebentureHoldingsCard holdings={[DOWNGRADED_HOLDING]} onSell={noop} />);
    expect(html).toContain("Nota A na compra, CCC hoje");
    expect(html).toContain("10.000,00");
    expect(html).toContain("9.168,97");
    expect(html).toContain("−R$ 831,03 da curva");
  });

  it("nota sem mudança mostra só a de hoje, sem perda", () => {
    const html = render(
      <DebentureHoldingsCard
        holdings={[{ ...DOWNGRADED_HOLDING, grade: "A", market_value: "10000.00", net_sale_value: "10000.00" }]}
        onSell={noop}
      />,
    );
    expect(html).not.toContain("na compra,");
    expect(html).not.toContain("da curva</span>");
  });
});

describe("calote", () => {
  it("com oferta à vista, mostra os dois lados em reais e até quando a oferta vale", () => {
    const html = render(<DebentureClaimCard claim={CLAIM_WITH_OFFER} />);
    expect(html).toContain("Calote da Oi");
    expect(html).toContain("Receber R$ 2.000,00 agora");
    expect(html).toContain("Esperar até 12/03/2021: entre R$ 1.000,00 e R$ 7.000,00");
    expect(html).toContain("Se você não escolher, espera o acordo. A oferta à vista vale até 12/04/2020.");
  });

  it("sem oferta à vista, só resta esperar a liquidação", () => {
    const html = render(<DebentureClaimCard claim={PLAYER_COMPANY_CLAIM} />);
    expect(html).not.toContain("agora");
    expect(html).toContain("Esperar até 12/03/2021: o que a liquidação da empresa render");
  });

  it("depois do acordo, diz quanto ele pagou", () => {
    const html = render(<DebentureClaimCard claim={{ ...CLAIM_WITH_OFFER, paid: "3500.00" }} />);
    expect(html).toContain("O acordo pagou");
    expect(html).toContain("3.500,00");
    expect(html).not.toContain("Receber");
  });
});

describe("nota na página da ação", () => {
  it("explica a nota pela oscilação e pela queda, com o histórico mensal", () => {
    const html = render(<StockGradeCard grade={GRADED_STOCK} />);
    expect(html).toContain("A ação oscila 30% ao ano e está 15% abaixo do pico de 12 meses: 30 + 15 = 45, nota A.");
    expect(html).toContain("dez/23");
    expect(html).toContain("fev/24");
  });

  it("ação nova fica sem nota e diz por quê", () => {
    const html = render(
      <StockGradeCard grade={{ ticker: "NOVA3", grade: null, volatility: null, drawdown: null, history: [] }} />,
    );
    expect(html).toContain("menos de 6 meses de preço");
  });
});
