import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import type { Permission } from "@/types";
import SettingsPage from "./settings";

const room = vi.hoisted(() => ({ isHost: false }));

vi.mock("@/shared/hooks/useAuth", () => ({ useAuth: () => ({ user: { nickname: "Ana" } }) }));
vi.mock("@/shared/hooks/useCan", () => ({
  useCan: (permission: Permission) => permission === "RUN_MATCH" || room.isHost,
}));
vi.mock("../components/invite-card", () => ({ InviteCard: () => "cartao-do-convite" }));
vi.mock("../components/app-folders-card", () => ({ AppFoldersCard: () => null }));
vi.mock("../components/danger-zone-card", () => ({ DangerZoneCard: () => null }));
vi.mock("../components/journal-settings-card", () => ({ JournalSettingsCard: () => null }));
vi.mock("../components/match-card", () => ({ MatchCard: () => null }));
vi.mock("../components/news-position-card", () => ({ NewsPositionCard: () => null }));
vi.mock("../components/notifications-card", () => ({ NotificationsCard: () => null }));
vi.mock("../components/profile-card", () => ({ ProfileCard: () => null }));
vi.mock("../components/tutorial-style-card", () => ({ TutorialStyleCard: () => null }));

describe("cartão do convite em Configurações", () => {
  it("o host vê, e o promovido não", () => {
    room.isHost = true;
    expect(renderToStaticMarkup(<SettingsPage />)).toContain("cartao-do-convite");

    room.isHost = false;
    expect(renderToStaticMarkup(<SettingsPage />)).not.toContain("cartao-do-convite");
  });
});
