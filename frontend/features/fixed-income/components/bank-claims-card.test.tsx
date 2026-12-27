import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { BankClaimsCard } from "./bank-claims-card";

describe("valor a receber de banco quebrado", () => {
  it("separa o que o FGC garante do que depende do rateio e diz o dia", () => {
    const html = renderToStaticMarkup(
      <BankClaimsCard
        claims={{
          value: "400000",
          networth_pct: "0.8",
          items: [
            {
              id: 1,
              bank_name: "Banco Aurora",
              title_name: "CDB Banco Aurora",
              value: "400000",
              covered: "250000",
              broken_on: "2015-03-10",
              payday: "2015-05-10",
            },
          ],
        }}
      />,
    );

    expect(html).toContain("250.000,00");
    expect(html).toContain("150.000,00");
    expect(html).toContain("10/05/2015");
  });
});
