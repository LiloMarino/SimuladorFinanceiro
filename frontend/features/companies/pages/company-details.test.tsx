import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { displayResult } from "@/shared/lib/utils/display";
import { formatMoney } from "@/shared/lib/utils/format";
import type { CompanyPanel } from "@/types";
import { CompanyVisitor } from "../components/company-visitor";
import { OWNER_ID, panel, room } from "../lib/company.fixture";
import { CompanyDetailsContent } from "./company-details";

vi.mock("@/shared/hooks/useRealtime", () => ({ useRealtime: () => {} }));
vi.mock("@/shared/hooks/usePageLabel", () => ({ default: () => ({ label: "" }) }));
vi.mock("@/shared/hooks/queries/usePortfolio", () => ({ usePortfolio: () => ({ data: undefined }) }));

const queryClient = new QueryClient();
afterEach(() => queryClient.clear());

const render = (data: CompanyPanel, tab: string) =>
  renderToStaticMarkup(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[`/companies/3?tab=${tab}`]}>
        <CompanyDetailsContent panel={data} playerId={OWNER_ID} blockedUntil={null} />
      </MemoryRouter>
    </QueryClientProvider>,
  );

/** A abertura do botão com o rótulo pedido, onde fica o `disabled`. */
const buttonTag = (html: string, label: string) =>
  html.slice(0, html.indexOf(label)).split("<button").at(-1)?.split(">")[0] ?? "";

describe("painel da empresa do dono", () => {
  it("a visão geral mostra o lucro do mês, o caixa, o estoque e o que segurou a venda", () => {
    const html = render(panel, "overview");

    expect(html).toContain("Lucro do último mês");
    expect(html).toContain("9.900,00");
    expect(html).toContain(`${displayResult(8400)} no último mês`);
    expect(html).toContain("A procura.");
    expect(buttonTag(html, "Aportar dinheiro")).not.toContain("disabled=");
  });

  it("a operação leva o plano gravado e só salva quando ele muda", () => {
    const html = render(panel, "operation");

    expect(html).toContain(`value="${formatMoney("10000")}"`);
    expect(html).toContain("Vale a partir do mês seguinte.");
    expect(buttonTag(html, "Salvar plano")).toContain("disabled");
    expect(buttonTag(html, "Abrir uma fábrica")).not.toContain("disabled=");
  });

  it("a mudança marcada aparece com o plano de agora e o do mês seguinte", () => {
    const html = render({ ...panel, next_plan: { ...panel.plan, price: "92.00" } }, "operation");

    expect(html).toContain("Mudança marcada para o mês seguinte.");
    expect(html).toContain(`value="${formatMoney("9200")}"`);
  });

  it("o resultado traz a conta do mês linha a linha", () => {
    const html = render(panel, "result");

    expect(html).toContain("Custo do que vendeu");
    expect(html).toContain("Desgaste das fábricas");
    expect(html).toContain("Lucro do mês");
  });

  it("avisa o caixa curto e a fábrica parada", () => {
    const html = render({ ...panel, months_of_cash: "2", next_plan: { ...panel.plan, production: 0 } }, "overview");

    expect(html).toContain("O caixa paga 2,0 meses no ritmo de agora.");
    expect(html).toContain("1 fábrica vai ficar parada.");
  });
});

describe("empresa quebrada", () => {
  const broken = { ...panel, broken_on: "2015-06-30" };

  it("diz quando quebrou e desliga as decisões", () => {
    const overview = render(broken, "overview");
    const operation = render(broken, "operation");

    expect(overview).toContain("A empresa quebrou em 30/06/2015.");
    expect(buttonTag(overview, "Aportar dinheiro")).toContain("disabled");
    expect(buttonTag(operation, "Salvar plano")).toContain("disabled");
    expect(buttonTag(operation, "Abrir uma fábrica")).toContain("disabled");
  });
});

describe("empresa de outro jogador", () => {
  const other = room.companies[1]!;
  const html = renderToStaticMarkup(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>
        <CompanyVisitor company={other} sector={null} playerId={OWNER_ID} />
      </MemoryRouter>
    </QueryClientProvider>,
  );

  it("mostra o que é público, sem as decisões do dono", () => {
    expect(html).toContain("Empresa de Bruno");
    expect(html).toContain("8,1%");
    expect(html).toContain("ver na renda variável");
    expect(html).not.toContain("Salvar plano");
    expect(html).not.toContain("Aportar dinheiro");
  });
});
