import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import type { ProfessionMechanic } from "@/types";
import { BankerBlock } from "./banker-block";

type Banker = Extract<ProfessionMechanic, { kind: "banker" }>;

const cdb = (years: number, applied: string, maturity: string): Banker["cdbs"][number] => ({
  years,
  annual_rate: "0.1276",
  treasury_rate: "0.1176",
  cap: "6000",
  applied,
  current_value: applied,
  maturity_date: maturity,
});

const render = (banker: Banker) =>
  renderToStaticMarkup(
    <MemoryRouter>
      <BankerBlock mechanic={banker} />
    </MemoryRouter>,
  );

describe("BankerBlock", () => {
  it("com os três tetos cheios, avisa e dá a data do próximo vencimento", () => {
    const html = render({
      kind: "banker",
      status: "LOCKED",
      cdbs: [cdb(1, "6000", "2012-03-05"), cdb(2, "6000", "2013-03-05"), cdb(3, "6000", "2014-03-05")],
    });
    expect(html).toContain("Tetos cheios.");
    expect(html).toContain("Cada CDB aceita até 1 salário líquido.");
    expect(html).toContain("O de 1 ano vence em");
    expect(html).toContain("05/03/2012");
    expect(html).toContain("libera");
    expect(html).toContain("Teto cheio");
  });

  it("com espaço sob o teto, não mostra o aviso", () => {
    const html = render({
      kind: "banker",
      status: "ACTIVE",
      cdbs: [cdb(1, "2000", "2012-03-05"), cdb(2, "0", "2013-03-05"), cdb(3, "0", "2014-03-05")],
    });
    expect(html).not.toContain("Tetos cheios.");
  });
});
