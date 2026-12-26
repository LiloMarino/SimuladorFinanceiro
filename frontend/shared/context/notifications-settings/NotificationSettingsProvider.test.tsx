import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import type { Session } from "@/types";
import { NotificationSettingsProvider } from "./NotificationSettingsProvider";

const page = vi.hoisted(() => ({
  session: null as Pick<Session, "authenticated"> | null,
  read: vi.fn<(options: { enabled: boolean }) => { data: undefined }>(() => ({ data: undefined })),
}));

vi.mock("@/shared/hooks/useAuth", () => ({ useAuth: () => ({ session: page.session }) }));
vi.mock("@/shared/hooks/queries/useNotificationSettings", () => ({ useNotificationSettings: page.read }));
vi.mock("@/shared/hooks/mutations/useUpdateNotificationSettings", () => ({
  useUpdateNotificationSettings: () => ({ mutate: vi.fn<() => void>() }),
}));

describe("preferências de avisos", () => {
  it.each([
    ["enquanto a sessão carrega", null, false],
    ["na tela de login", { authenticated: false }, false],
    ["com a sessão aberta", { authenticated: true }, true],
  ])("%s, a leitura espera a conta", (_, session, enabled) => {
    page.session = session;
    renderToStaticMarkup(<NotificationSettingsProvider>jogo</NotificationSettingsProvider>);
    expect(page.read).toHaveBeenLastCalledWith({ enabled });
  });
});
