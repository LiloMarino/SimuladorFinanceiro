import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { AuthContext } from "@/shared/context/auth/AuthContext";
import type { FundDetails, Session } from "@/types";
import type { AssemblyCurrent } from "../lib/fund-assembly";
import { AssemblyVoteCard } from "./assembly-vote-card";

const CONVENER_PLAYER_ID = 7;

const fund = { id: 1, my_role: "viewer", assembly: { my_quotas: "0" } } as unknown as FundDetails;

const assembly: AssemblyCurrent = {
  id: 1,
  agenda: "FEE_INCREASE",
  status: "VOTING",
  convener_player_id: CONVENER_PLAYER_ID,
  convener_nickname: "Ana",
  candidate_player_id: null,
  candidate_nickname: null,
  fee: {
    management_from: "0.015000",
    management_to: "0.020000",
    performance_from: "0.200000",
    performance_to: "0.200000",
  },
  risk_type_change: null,
  merge: null,
  called_on: "2026-11-18",
  started_on: "2026-11-18",
  ends_on: "2026-11-24",
  session: 1,
  sessions: 5,
  tally: { in_favor: "400", against: "100", abstention: "500", total: "1000", missing_to_win: "0" },
  voters: [],
  non_voting: "0",
  bots: null,
  market: null,
  my_vote: null,
  can_vote: false,
};

// A conta de id 3 joga como o jogador `playerId`: os dois ids nunca coincidem no teste
const render = (playerId: number | null) => {
  const session: Session = {
    authenticated: true,
    user: { id: 3, client_id: "c", nickname: "Eu" },
    pending_join: false,
    player_id: playerId,
  };
  return renderToStaticMarkup(
    <AuthContext.Provider
      value={{
        session,
        user: session.user,
        logout: () => Promise.resolve(),
        deleteAccount: () => Promise.resolve(),
        loading: false,
        entryError: null,
      }}
    >
      <AssemblyVoteCard fund={fund} assembly={assembly} />
    </AuthContext.Provider>,
  );
};

describe("AssemblyVoteCard", () => {
  it("diz você quando o id do jogador na partida é o de quem convocou", () => {
    expect(render(CONVENER_PLAYER_ID)).toContain("Proposta por você em");
  });

  it("mostra o apelido de quem convocou para os demais jogadores", () => {
    expect(render(8)).toContain("Proposta por Ana em");
  });
});
