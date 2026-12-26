import { renderToStaticMarkup } from "react-dom/server";
import { afterAll, beforeAll, describe, expect, it, vi } from "vitest";
import type { Permission, TunnelStatus } from "@/types";
import { InviteBanner } from "./invite-banner";

const server = vi.hoisted(() => ({ status: undefined as TunnelStatus | undefined, canOpenTunnel: false }));

vi.mock("@/shared/hooks/useCan", () => ({
  useCan: (permission: Permission) => permission === "OPEN_TUNNEL" && server.canOpenTunnel,
}));
vi.mock("@/shared/hooks/queries/useTunnelStatus", () => ({ useTunnelStatus: () => ({ data: server.status }) }));
vi.mock("@/shared/hooks/mutations/useStartTunnel", () => ({ useStartTunnel: () => ({ isPending: false }) }));
vi.mock("@/shared/hooks/mutations/useStopTunnel", () => ({ useStopTunnel: () => ({ isPending: false }) }));

const LAN = "http://192.168.0.10:8000";
const INTERNET = "https://sala-do-jogo.trycloudflare.com";

beforeAll(() => vi.stubGlobal("window", { location: { host: "localhost:8000" } }));
afterAll(() => vi.unstubAllGlobals());

function render(changes: Partial<TunnelStatus>, isHost: boolean) {
  server.canOpenTunnel = isHost;
  server.status = {
    lan_url: LAN,
    internet_state: "off",
    internet_url: null,
    download_percent: null,
    error: null,
    ...changes,
  };
  return renderToStaticMarkup(<InviteBanner />);
}

describe("quadro do convite", () => {
  it("desligado, só o host vê o botão e o aviso sobre o link", () => {
    const host = render({}, true);
    expect(host).toContain(LAN);
    expect(host).toContain("Gerar link pela internet");
    expect(host).toContain("O link muda a cada vez que é gerado, e quem tiver o link entra na sala.");

    const guest = render({}, false);
    expect(guest).toContain(LAN);
    expect(guest).not.toContain("internet");
  });

  it("baixando, mostra o percentual", () => {
    const html = render({ internet_state: "downloading", download_percent: 42 }, true);
    expect(html).toContain("só na primeira vez");
    expect(html).toContain("· 42%");
    expect(html).toContain('aria-valuenow="42"');
    expect(html).toContain("Cancelar");
  });

  it("conectando, quem não é host acompanha sem poder cancelar", () => {
    const html = render({ internet_state: "connecting" }, false);
    expect(html).toContain("Gerando o link…");
    expect(html).not.toContain("Cancelar");
  });

  it("no ar, todos veem e copiam os dois links, e só o host desliga", () => {
    const online = { internet_state: "online", internet_url: INTERNET } as const;

    const guest = render(online, false);
    expect(guest).toContain(LAN);
    expect(guest).toContain(INTERNET);
    expect(guest).toContain("Copiar o link da internet");
    expect(guest).toContain("quem tiver o link entra na sala");
    expect(guest).not.toContain("Desligar");

    expect(render(online, true)).toContain("Desligar");
  });

  it("falhou, mostra o motivo e o host tenta de novo", () => {
    const failed = { internet_state: "failed", error: "O link caiu." } as const;

    const host = render(failed, true);
    expect(host).toContain("O link caiu.");
    expect(host).toContain("Tentar de novo");
    expect(render(failed, false)).not.toContain("Tentar de novo");
  });
});
