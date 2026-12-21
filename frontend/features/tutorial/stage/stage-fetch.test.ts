import { afterEach, describe, expect, it, vi } from "vitest";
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

  it("deixa o histórico da carteira seguir para a rede", async () => {
    const network = vi.fn().mockResolvedValue(new Response("[]"));
    const fakeWindow = windowWithNetwork(network);

    await fakeWindow.fetch("/api/portfolio/history");

    expect(network).toHaveBeenCalledTimes(1);
  });
});
