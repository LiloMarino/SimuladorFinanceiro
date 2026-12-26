import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import type { Permission, RoomPlayer } from "@/types";
import { LobbyPlayersList } from "./lobby-player-list";

const room = vi.hoisted(() => {
  const person = (nickname: string, role: "HOST" | "MODERATOR" | "PLAYER") => ({
    nickname,
    color: "chart-1",
    team: null,
    profession: null,
    party: null,
    activity: null,
    bot: null,
    role,
  });
  return {
    permissions: [] as string[],
    players: [person("Ana", "HOST"), person("Bia", "MODERATOR"), person("Caio", "PLAYER")],
  };
});

vi.mock("@/shared/hooks/useAuth", () => ({ useAuth: () => ({ user: { nickname: "Zeca" } }) }));
vi.mock("@/shared/hooks/useCan", () => ({ useCan: (permission: Permission) => room.permissions.includes(permission) }));
vi.mock("@/shared/hooks/queries/useRoomPlayers", () => ({
  useRoomPlayers: () => ({ data: room.players as RoomPlayer[] }),
}));
vi.mock("@/shared/hooks/queries/useSimulationSettings", () => ({ useSimulationSettings: () => ({ data: undefined }) }));
vi.mock("@/shared/hooks/queries/useBotStrategies", () => ({ useBotStrategies: () => ({ data: [] }) }));
vi.mock("@/shared/hooks/queries/useSimulationList", () => ({ useSimulationList: () => ({ data: [] }) }));
vi.mock("../hooks/queries/usePreparations", () => ({ usePreparations: () => ({ data: undefined }) }));
vi.mock("../hooks/useApplyColorPreference", () => ({ useApplyColorPreference: () => undefined }));

const render = (permissions: Permission[]) => {
  room.permissions = permissions;
  return renderToStaticMarkup(
    <QueryClientProvider client={new QueryClient()}>
      <LobbyPlayersList
        hostNickname="Ana"
        savedPlayers={[]}
        selectedSimulationId={null}
        grouping="INDIVIDUAL"
        teamPicker={false}
        naming="COLOR"
        professions={false}
        professionRules={{} as never}
        governmentEnabled={false}
      />
    </QueryClientProvider>,
  );
};

const menuOf = (nickname: string) => `aria-label="Opções de ${nickname}"`;

describe("o menu de cada pessoa da sala", () => {
  it("quem promove alcança todos menos o host", () => {
    const html = render(["MANAGE_ROOM", "PROMOTE"]);

    expect(html).not.toContain(menuOf("Ana"));
    expect(html).toContain(menuOf("Bia"));
    expect(html).toContain(menuOf("Caio"));
  });

  it("o promovido só alcança o jogador comum", () => {
    const html = render(["MANAGE_ROOM"]);

    expect(html).not.toContain(menuOf("Ana"));
    expect(html).not.toContain(menuOf("Bia"));
    expect(html).toContain(menuOf("Caio"));
  });

  it("o jogador comum não tem menu nem o convite de bot", () => {
    const html = render([]);

    expect(html).not.toContain("Opções de");
    expect(html).not.toContain("Adicionar bot");
  });

  it("o cartão diz quem é promovido", () => {
    expect(render([])).toContain("Promovido");
  });
});
