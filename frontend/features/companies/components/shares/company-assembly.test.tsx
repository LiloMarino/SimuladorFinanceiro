import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import type { ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import type { CompanyShares } from "@/types";
import { CompanyAssembly } from "./company-assembly";

vi.mock("@/shared/components/ui/dialog", () => {
  const Pass = ({ children }: { children?: ReactNode }) => <div>{children}</div>;
  return {
    Dialog: Pass,
    DialogBody: Pass,
    DialogContent: Pass,
    DialogDescription: Pass,
    DialogFooter: Pass,
    DialogHeader: Pass,
    DialogTitle: Pass,
  };
});
// O diálogo fica aberto na marcação, com a explicação de cada indicado à vista
vi.mock("@/shared/components/option-select", () => ({
  OptionSelect: ({ options }: { options: { value: string; description: string }[] }) => (
    <ul>
      {options.map((option) => (
        <li key={option.value}>{option.description}</li>
      ))}
    </ul>
  ),
}));
vi.mock("@/shared/hooks/useAuth", () => ({ useAuth: () => ({ user: { nickname: "Caio" } }) }));
vi.mock("@/shared/hooks/queries/useRoomPlayers", () => ({
  useRoomPlayers: () => ({ data: [{ nickname: "Bia", bot: null, color: null }] }),
}));
vi.mock("../../hooks/queries/useCompanies", () => ({ useCompanies: () => ({ data: undefined }) }));

const CANDIDATE_ID = 9;

const shares = {
  id: 1,
  name: "Aurora",
  owner_player_id: 7,
  rules: { assembly_sessions: 7, invite_sessions: 3 },
  assembly: {
    options: [],
    history: [],
    current: [
      {
        id: 5,
        status: "INVITED",
        convener_player_id: 8,
        convener_nickname: "Ana",
        candidate_player_id: CANDIDATE_ID,
        candidate_nickname: "Caio",
        ends_on: "2015-05-08",
      },
    ],
  },
} as unknown as CompanyShares;

const html = () =>
  renderToStaticMarkup(
    <QueryClientProvider client={new QueryClient()}>
      <CompanyAssembly shares={shares} playerId={CANDIDATE_ID} onDefend={null} />
    </QueryClientProvider>,
  ).replace(/<!-- -->/g, "");

describe("os prazos da assembleia da empresa vêm das regras da partida", () => {
  it("o da votação, na regra, no convite e no diálogo", () => {
    expect(html()).toContain("a votação dura 7 pregões");
    expect(html()).toContain("a votação abre por 7 pregões");
    expect(html()).toContain("Os acionistas votam por 7 pregões");
  });

  it("o do convite, no indicado que o diálogo oferece", () => {
    expect(html()).toContain("Precisa aceitar o convite em até 3 pregões");
  });
});
