import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { FundDetails, FundIssuanceEstimate } from "@/types";
import { FundIssuanceCard } from "./fund-issuance-card";

type Issuance = NonNullable<FundDetails["issuance"]>;

/** O dinheiro sai com espaço fixo; o texto se compara com espaço comum. */
const text = (markup: string) =>
  markup
    .replace(/<[^>]+>/g, "")
    .replace(/&nbsp;|\s/g, " ")
    .replace(/\s+/g, " ");

const estimate = (overrides: Partial<FundIssuanceEstimate> = {}): FundIssuanceEstimate => ({
  quotas_min: "115",
  quotas_max: "130",
  raised_min: "11470",
  raised_max: "12940",
  commission_min: "30",
  commission_max: "60",
  performance: 0.02,
  premium: 0.1,
  pool_limited: false,
  ...overrides,
});

const emptyEstimate = (overrides: Partial<FundIssuanceEstimate> = {}) =>
  estimate({
    quotas_min: "0",
    quotas_max: "0",
    raised_min: "0",
    raised_max: "0",
    commission_min: "0",
    commission_max: "0",
    ...overrides,
  });

const issuance = (overrides: Partial<Issuance> = {}): Issuance => ({
  id: 1,
  announced_on: "2026-11-02",
  quotas: "1000",
  price: "100",
  preference_ends_on: "2026-11-09",
  ends_on: "2026-11-16",
  sold: "400",
  closed_on: null,
  book_price: null,
  phase: "preference",
  raised: "40000",
  my_rights: "322",
  my_bought: "22",
  estimate: estimate(),
  ...overrides,
});

const render = (current: Issuance | null) =>
  renderToStaticMarkup(
    <FundIssuanceCard fund={{ issuance: current } as unknown as FundDetails} onBuyPreference={() => undefined} />,
  );

describe("FundIssuanceCard", () => {
  it("na preferência é um resumo: vendidas de total, prazos, captação estimada e o botão", () => {
    const html = render(issuance());
    const content = text(html);

    expect(content).toContain("400 de 1.000 cotas vendidas a R$ 100,00 cada, somando R$ 40.000,00");
    expect(content).toContain("A preferência vai até 09/11/2026 e a sobra, até 16/11/2026.");
    expect(content).toContain("R$ 11.470,00 a R$ 12.940,00");
    expect(content).toContain("115 a 130 cotas");
    expect(content).toContain("300");
    expect(content).toContain("Comprar com preferência");
  });

  it("é só leitura: sem campo de entrada nem a lista de quem compra e quando", () => {
    const html = render(issuance());

    expect(html).not.toMatch(/<input|<textarea|<select|role="textbox"|role="spinbutton"/);
    expect(text(html)).not.toContain("Quem compra e quando");
  });

  it("sem direito restante o botão some e o resto do resumo fica", () => {
    const content = text(render(issuance({ my_rights: "322", my_bought: "322" })));

    expect(content).not.toContain("Comprar com preferência");
    expect(content).toContain("400 de 1.000 cotas vendidas");
    expect(content).toContain("R$ 11.470,00 a R$ 12.940,00");
  });

  it("com a estimativa zerada mostra o motivo", () => {
    const content = text(render(issuance({ estimate: emptyEstimate({ performance: -0.02, premium: 0 }) })));

    expect(content).toContain("R$ 0,00");
    expect(content).toContain(
      "Nenhum bot acha o preço justo, e o formador de mercado só compra com a gestora acima do CDI ou a cota em ágio: a gestora rende 2 pontos abaixo do CDI e a cota não tem ágio.",
    );
  });

  it("na sobra manda comprar pelo livro de ofertas e não oferece a preferência", () => {
    const content = text(render(issuance({ phase: "leftover" })));

    expect(content).toContain("compre pelo livro de ofertas, ao preço fixo");
    expect(content).not.toContain("Comprar com preferência");
    expect(content).toContain("sobra aberta a todos");
  });
});
