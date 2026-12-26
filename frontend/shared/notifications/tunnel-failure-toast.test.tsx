import { renderToStaticMarkup } from "react-dom/server";
import { beforeEach, describe, expect, it, vi } from "vitest";
import type { TunnelStatus } from "@/types";
import { GlobalNotifications } from "./GlobalNotifications";

type Warning = { title: string; description: string; action: { onClick: () => void } };

const room = vi.hoisted(() => ({
  isHost: true,
  pathname: "/",
  handlers: new Map<string, (data: unknown) => void>(),
  warnings: [] as Warning[],
  navigate: vi.fn<(path: string) => void>(),
}));

vi.mock("sonner", () => ({
  toast: {
    warning: (title: string, options: Omit<Warning, "title">) => room.warnings.push({ title, ...options }),
  },
}));
vi.mock("react-router-dom", () => ({
  useLocation: () => ({ pathname: room.pathname }),
  useNavigate: () => room.navigate,
}));
vi.mock("@tanstack/react-query", () => ({ useQueryClient: () => ({}) }));
vi.mock("@/shared/hooks/useAuth", () => ({
  useAuth: () => ({ session: { authenticated: true }, logout: vi.fn() }),
}));
vi.mock("@/shared/hooks/useNotificationPreferences", () => ({
  useNotificationPreferences: () => ({ isToastOn: () => true }),
}));
vi.mock("@/shared/hooks/queries/useSimulationSettings", () => ({
  useSimulationSettings: () => ({ data: { permissions: room.isHost ? ["RUN_MATCH", "OPEN_TUNNEL"] : ["RUN_MATCH"] } }),
}));
vi.mock("@/shared/hooks/useRealtime", () => ({
  useRealtime: (event: string, callback: (data: unknown) => void, enabled = true) => {
    if (enabled) room.handlers.set(event, callback);
  },
}));

const LINK_DOWN = "O link caiu.";

/** Monta os avisos e entrega o estado do link, como o servidor faz. */
function receive(state: TunnelStatus["internet_state"]) {
  renderToStaticMarkup(<GlobalNotifications />);
  const status: TunnelStatus = {
    lan_url: null,
    internet_state: state,
    internet_url: null,
    download_percent: null,
    error: state === "failed" ? LINK_DOWN : null,
  };
  room.handlers.get("tunnel_status_update")?.(status);
}

beforeEach(() => {
  room.isHost = true;
  room.pathname = "/";
  room.handlers.clear();
  room.warnings.length = 0;
  room.navigate.mockClear();
});

describe("aviso de falha do link pela internet", () => {
  it("o host recebe o motivo, e a ação leva a Configurações", () => {
    receive("failed");

    expect(room.warnings).toMatchObject([{ title: "O link pela internet falhou", description: LINK_DOWN }]);
    room.warnings[0]?.action.onClick();
    expect(room.navigate).toHaveBeenCalledWith("/settings");
  });

  it("o promovido, que não gera o link, fica sem o aviso", () => {
    room.isHost = false;
    receive("failed");
    expect(room.warnings).toEqual([]);
  });

  it.each(["/settings", "/lobby"])("em %s o quadro mostra a falha e dispensa o aviso", (pathname) => {
    room.pathname = pathname;
    receive("failed");
    expect(room.warnings).toEqual([]);
  });

  it.each(["off", "downloading", "connecting", "online"] as const)("o estado %s não avisa", (state) => {
    receive(state);
    expect(room.warnings).toEqual([]);
  });
});
