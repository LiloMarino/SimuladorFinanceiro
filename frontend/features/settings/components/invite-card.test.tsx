import { renderToStaticMarkup } from "react-dom/server";
import { afterAll, beforeAll, describe, expect, it, vi } from "vitest";
import type { TunnelStatus } from "@/types";
import { InviteCard } from "./invite-card";

const server = vi.hoisted(() => ({ status: undefined as TunnelStatus | undefined }));

vi.mock("@/shared/hooks/useCan", () => ({ useCan: () => true }));
vi.mock("@/shared/hooks/queries/useTunnelStatus", () => ({ useTunnelStatus: () => ({ data: server.status }) }));
vi.mock("@/shared/hooks/mutations/useStartTunnel", () => ({ useStartTunnel: () => ({ isPending: false }) }));
vi.mock("@/shared/hooks/mutations/useStopTunnel", () => ({ useStopTunnel: () => ({ isPending: false }) }));

const LAN = "192.168.0.10:8000";
const INTERNET = "sala-do-jogo.trycloudflare.com";
const WARNING = "quem tiver o link entra na sala";

beforeAll(() => vi.stubGlobal("window", { location: { host: "localhost:8000" } }));
afterAll(() => vi.unstubAllGlobals());

function render(changes: Partial<TunnelStatus>) {
  server.status = {
    lan_url: `http://${LAN}`,
    internet_state: "off",
    internet_url: null,
    download_percent: null,
    error: null,
    ...changes,
  };
  return renderToStaticMarkup(<InviteCard />);
}

describe("cartão do convite em Configurações", () => {
  it("desligado, a rede local vem primeiro e o aviso acompanha o botão", () => {
    const html = render({});
    expect(html.indexOf(LAN)).toBeLessThan(html.indexOf("Gerar link"));
    expect(html).toContain(WARNING);
  });

  it("no ar, o link da internet vem primeiro, com o aviso e o Desligar", () => {
    const html = render({ internet_state: "online", internet_url: `https://${INTERNET}` });
    expect(html.indexOf(`>${INTERNET}<`)).toBeGreaterThan(-1);
    expect(html.indexOf(`>${INTERNET}<`)).toBeLessThan(html.indexOf(`>${LAN}<`));
    expect(html).toContain("No ar");
    expect(html).toContain("Desligar");
    expect(html).toContain(WARNING);
  });

  it.each([
    [{ internet_state: "downloading", download_percent: 42 }, "· 42%", "Cancelar"],
    [{ internet_state: "connecting" }, "Gerando o link…", "Cancelar"],
    [{ internet_state: "failed", error: "O link caiu." }, "O link caiu.", "Gerar outro"],
  ] as const)("em %o, conta o andamento e oferece a ação", (status, text, action) => {
    const html = render(status);
    expect(html).toContain(text);
    expect(html).toContain(action);
  });
});
