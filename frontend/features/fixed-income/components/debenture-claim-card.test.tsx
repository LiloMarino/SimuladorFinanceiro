import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import type { ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";
import { CLAIM_WITH_OFFER, PLAYER_COMPANY_CLAIM } from "../test/fixtures";
import { DebentureClaimCard } from "./debenture-claim-card";

const client = new QueryClient();
afterEach(() => client.clear());

// O formato de reais usa espaço que não quebra a linha; aqui ele vira espaço comum
const render = (node: ReactNode) =>
  renderToStaticMarkup(
    <QueryClientProvider client={client}>
      <MemoryRouter>{node}</MemoryRouter>
    </QueryClientProvider>,
  ).replace(/\u00a0/g, " ");

describe("calote", () => {
  it("com oferta à vista, mostra os dois lados em reais e até quando a oferta vale", () => {
    const html = render(<DebentureClaimCard claim={CLAIM_WITH_OFFER} />);
    expect(html).toContain("Calote da Oi");
    expect(html).toContain("Receber R$ 2.000,00 agora");
    expect(html).toContain("Esperar até 12/03/2021: entre R$ 1.000,00 e R$ 7.000,00");
    expect(html).toContain("Se você não escolher, espera o acordo. A oferta à vista vale até 12/04/2020.");
  });

  it("na quebra da empresa de um jogador, diz o que a liquidação pagou", () => {
    const html = render(<DebentureClaimCard claim={PLAYER_COMPANY_CLAIM} />);
    expect(html).toContain("A Padaria do Zé quebrou");
    expect(html).toContain("A liquidação da empresa pagou");
    expect(html).toContain("4.000,00");
    expect(html).not.toContain("Receber");
    expect(html).not.toContain("Esperar");
  });

  it("depois do acordo, diz quanto ele pagou", () => {
    const html = render(<DebentureClaimCard claim={{ ...CLAIM_WITH_OFFER, paid: "3500.00" }} />);
    expect(html).toContain("O acordo pagou");
    expect(html).toContain("3.500,00");
    expect(html).not.toContain("Receber");
  });
});

describe("imposto no acerto do calote", () => {
  it("diz o que a empresa pagou e o que entrou no caixa depois do IR", () => {
    const html = render(<DebentureClaimCard claim={{ ...PLAYER_COMPANY_CLAIM, paid: "4000.00", tax: "500.00" }} />);
    expect(html).toContain("4.500,00");
    expect(html).toContain("500,00 de IR sobre o rendimento, entraram");
    expect(html).toContain("4.000,00 no seu caixa.");
  });
});
