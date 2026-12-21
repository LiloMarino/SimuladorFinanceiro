import { afterEach, describe, expect, it, vi } from "vitest";
import { STAGE_FI_IDS } from "./fake-fixed-income";
import { installStageFetch } from "./stage-fetch";

// O palco troca o `fetch` da janela; o teste entrega uma janela mínima com a rede simulada.
function windowWithNetwork(network: typeof fetch) {
  const fakeWindow = { fetch: network };
  vi.stubGlobal("window", fakeWindow);
  installStageFetch();
  return fakeWindow;
}

describe("installStageFetch", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("responde a posição do ativo do palco vazia, sem ir à rede", async () => {
    const network = vi.fn();
    const fakeWindow = windowWithNetwork(network);

    const response = await fakeWindow.fetch("/api/portfolio/PETR4");
    const position = (await response.json()) as { ticker: string; size: string };

    expect(position).toMatchObject({ ticker: "PETR4", size: "0" });
    expect(network).not.toHaveBeenCalled();
  });

  it("simula o empréstimo do exemplo pela Tabela Price, sem ir à rede", async () => {
    const network = vi.fn();
    const fakeWindow = windowWithNetwork(network);

    const response = await fakeWindow.fetch("/api/credit/quote?amount=50000&term_months=24");
    const quote = (await response.json()) as { installment: string; term_months: number };

    expect(quote).toMatchObject({ installment: "2402.01", term_months: 24 });
    expect(network).not.toHaveBeenCalled();
  });

  it("cota o resgate do título de renda fixa do exemplo pelo momento do id, sem ir à rede", async () => {
    const network = vi.fn();
    const fakeWindow = windowWithNetwork(network);

    const early = await fakeWindow.fetch(`/api/fixed-income/${STAGE_FI_IDS.early}/redemption?amount=5004.39`);
    expect(await early.json()).toMatchObject({ net_amount: "5004.39", iof: "11.00", full: true });

    const late = await fakeWindow.fetch(`/api/fixed-income/${STAGE_FI_IDS.late}/redemption?amount=5475.04`);
    expect(await late.json()).toMatchObject({ net_amount: "5475.04", iof: "0.00", income_tax: "100.77" });
    expect(network).not.toHaveBeenCalled();
  });

  it("cota a aplicação e confirma o resgate do exemplo, sem ir à rede", async () => {
    const network = vi.fn();
    const fakeWindow = windowWithNetwork(network);

    const projection = await fakeWindow.fetch(`/api/fixed-income/${STAGE_FI_IDS.invest}/projection?amount=5000`);
    expect(await projection.json()).toMatchObject({ cash_before: "30000.00", cash_after: "25000.00" });

    const redeem = await fakeWindow.fetch(`/api/fixed-income/${STAGE_FI_IDS.late}/redeem`, { method: "POST" });
    expect(redeem.ok).toBe(true);
    expect(network).not.toHaveBeenCalled();
  });

  it("deixa um título de renda fixa que não é do palco seguir para a rede", async () => {
    const network = vi.fn().mockResolvedValue(new Response("{}"));
    const fakeWindow = windowWithNetwork(network);

    await fakeWindow.fetch("/api/fixed-income/outro/redemption?amount=1");

    expect(network).toHaveBeenCalledTimes(1);
  });

  it("deixa o histórico da carteira seguir para a rede", async () => {
    const network = vi.fn().mockResolvedValue(new Response("[]"));
    const fakeWindow = windowWithNetwork(network);

    await fakeWindow.fetch("/api/portfolio/history");

    expect(network).toHaveBeenCalledTimes(1);
  });
});
