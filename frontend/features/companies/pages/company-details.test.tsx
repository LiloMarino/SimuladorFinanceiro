import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { CompanyPanel } from "@/types";
import { BreakContractSummary } from "../components/contracts/break-contract-dialog";
import { ProposalComparison } from "../components/contracts/propose-card";
import { CompanyVisitor } from "../components/company-visitor";
import { companyKeys } from "../hooks/company-keys";
import { OWNER_ID, activeContract, contracts, panel, room } from "../lib/company.fixture";
import { CompanyDetailsContent } from "./company-details";

vi.mock("@/shared/hooks/useRealtime", () => ({ useRealtime: () => {} }));
vi.mock("@/shared/hooks/usePageLabel", () => ({ default: () => ({ label: "" }) }));
vi.mock("@/shared/hooks/queries/usePortfolio", () => ({ usePortfolio: () => ({ data: undefined }) }));

const queryClient = new QueryClient();
afterEach(() => queryClient.clear());

const plain = (html: string) => html.replace(/\u00a0/g, " ");

// O texto sai sem o espaço não separável que o real leva depois do "R$"
const render = (data: CompanyPanel, tab: string) =>
  plain(
    renderToStaticMarkup(
      <QueryClientProvider client={queryClient}>
        <MemoryRouter initialEntries={[`/companies/3?tab=${tab}`]}>
          <CompanyDetailsContent panel={data} playerId={OWNER_ID} blockedUntil={null} />
        </MemoryRouter>
      </QueryClientProvider>,
    ),
  );

/** A abertura do botão com o rótulo pedido, onde fica o `disabled`. */
const buttonTag = (html: string, label: string) =>
  html.slice(0, html.indexOf(label)).split("<button").at(-1)?.split(">")[0] ?? "";

describe("painel da empresa do dono", () => {
  it("a visão geral mostra o lucro do mês, o caixa, o estoque e o que segurou a venda", () => {
    const html = render(panel, "overview");

    expect(html).toContain("Lucro do último mês");
    expect(html).toContain("9.900,00");
    expect(html).toContain("R$ 8.400,00 no último mês");
    expect(html).toContain("A procura.");
    expect(buttonTag(html, "Aportar dinheiro")).not.toContain("disabled=");
  });

  it("a operação leva o plano gravado e só salva quando ele muda", () => {
    const html = render(panel, "operation");

    expect(html).toContain('value="R$ 100,00"');
    expect(html).toContain("Vale a partir do mês seguinte.");
    expect(buttonTag(html, "Salvar plano")).toContain("disabled");
    expect(buttonTag(html, "Abrir uma fábrica")).not.toContain("disabled=");
  });

  it("a mudança marcada aparece com o plano de agora e o do mês seguinte", () => {
    const html = render({ ...panel, next_plan: { ...panel.plan, price: "92.00" } }, "operation");

    expect(html).toContain("Mudança marcada para o mês seguinte.");
    expect(html).toContain('value="R$ 92,00"');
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

describe("aba Contratos", () => {
  const renderContracts = (data: CompanyPanel = panel, list = contracts) => {
    queryClient.setQueryData(companyKeys.contracts(data.company_id), list);
    return render(data, "contracts");
  };

  it("mostra o contrato em vigor com o que ele rende perto do preço de mercado", () => {
    const html = renderContracts();

    expect(html).toContain("Contratos em vigor");
    expect(html).toContain("Aço Serra");
    expect(html).toContain("faltam 4 meses");
    // (40 − 36) × 500 a favor de quem compra
    expect(html).toContain("+R$ 2.000,00");
    expect(buttonTag(html, "Romper")).not.toContain("disabled=");
  });

  it("a proposta recebida tem aceitar e recusar, e a enviada espera a resposta", () => {
    const html = renderContracts();

    expect(html).toContain("Metalúrgica Rio");
    expect(buttonTag(html, "Aceitar")).not.toContain("disabled=");
    expect(buttonTag(html, "Recusar")).not.toContain("disabled=");
    expect(html).toContain("Esperando a resposta");
    expect(buttonTag(html, "Retirar")).not.toContain("disabled=");
    expect(html).toContain("Recusado");
    expect(html).toContain("em 10/02/2015");
  });

  it("a proposta nova começa no preço de mercado e só sai com a empresa escolhida", () => {
    const html = renderContracts();

    expect(html).toContain('value="R$ 40,00"');
    expect(html).toContain("De R$ 28,00 a R$ 52,00.");
    expect(buttonTag(html, "Enviar a proposta")).toContain("disabled");
  });

  it("compara a proposta com o fornecedor do computador", () => {
    const fields = { partnerId: 4, price: "39,20", units: "400" };
    const buyer = plain(renderToStaticMarkup(<ProposalComparison fields={fields} range={contracts} side="buyer" />));
    const supplier = plain(
      renderToStaticMarkup(<ProposalComparison fields={fields} range={contracts} side="supplier" />),
    );

    // (43,20 − 39,20) × 400 = 1.600 por mês
    expect(buyer).toContain("Você economiza");
    expect(buyer).toContain("R$ 1.600,00");
    // (39,20 − 40) × 400 = −320 para quem fornece
    expect(supplier).toContain("−R$ 320,00");
    expect(supplier).toContain("Aço Serra economiza R$ 1.600,00 por mês");
  });

  it("romper mostra a multa em reais antes de confirmar", () => {
    const html = plain(renderToStaticMarkup(<BreakContractSummary contract={activeContract} />));

    expect(html).toContain("2.000 un.");
    expect(html).toContain("−R$ 14.400,00");
  });

  it("sem empresa compatível, diz que o fornecedor do computador atende e quanto cobra", () => {
    const html = renderContracts(panel, { ...contracts, contracts: [], partners: [] });

    expect(html).toContain("Nenhuma indústria na sala");
    expect(html).toContain("R$ 43,20 por unidade");
    expect(html).toContain("Nenhum contrato em vigor");
    expect(html).not.toContain("Enviar a proposta");
  });

  it("a empresa quebrada não responde, não propõe e não rompe", () => {
    const html = renderContracts({ ...panel, broken_on: "2015-06-30" });

    expect(buttonTag(html, "Aceitar")).toContain("disabled");
    expect(buttonTag(html, "Romper")).toContain("disabled");
    expect(buttonTag(html, "Enviar a proposta")).toContain("disabled");
  });

  it("a exportadora não tem a aba", () => {
    const html = render({ ...panel, sector: "EXPORTER" }, "contracts");

    expect(html).not.toContain("Contratos");
    expect(html).toContain("Lucro do último mês");
  });
});
