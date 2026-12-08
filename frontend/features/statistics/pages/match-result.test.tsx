import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

// A tela de resultado lê só a partida salva e o relatório de abertura; a lista de partidas fica de fora
const state = vi.hoisted(() => ({
  simulation: undefined as unknown,
  overview: undefined as unknown,
  listCalls: 0,
}));

vi.mock("@/shared/hooks/useAuth", () => ({ useAuth: () => ({ user: { nickname: "ana" } }) }));
vi.mock("@/shared/hooks/queries/useSimulationList", () => ({
  useSimulationList: () => {
    state.listCalls += 1;
    return { data: undefined, isLoading: true };
  },
}));
vi.mock("../hooks/queries/useSavedSimulation", () => ({
  useSavedSimulation: () => ({ data: state.simulation, error: null, refetch: () => {} }),
}));
vi.mock("@/shared/hooks/queries/useStatisticsReport", () => ({
  useStatisticsReport: () => ({
    data: state.overview,
    error: null,
    refetch: () => {},
    isFetchedAfterMount: state.overview !== undefined,
  }),
}));
vi.mock("../components/match-result/match-hero", () => ({
  MatchHero: () => <p>HERO</p>,
  MatchHeroSkeleton: () => <p>HERO_SKELETON</p>,
}));
vi.mock("../components/match-result/highlights-row", () => ({
  HighlightsRow: () => null,
  HighlightsSkeleton: () => <p>HIGHLIGHTS_SKELETON</p>,
}));
vi.mock("../components/match-result/match-achievements", () => ({ MatchAchievements: () => null }));
vi.mock("../components/match-result/team-pullers", () => ({ TeamPullers: () => null }));
vi.mock("../components/statistics-report", () => ({ StatisticsReport: () => null }));
vi.mock("../components/backtest-result/backtest-result-view", () => ({ BacktestResultView: () => null }));

import MatchResultPage from "./match-result";

function render() {
  return renderToStaticMarkup(
    <MemoryRouter initialEntries={["/match-result/7"]}>
      <Routes>
        <Route path="/match-result/:simulationId" element={<MatchResultPage />} />
      </Routes>
    </MemoryRouter>,
  );
}

describe("MatchResultPage", () => {
  beforeEach(() => {
    state.simulation = undefined;
    state.overview = undefined;
    state.listCalls = 0;
  });

  it("sai do esqueleto com a partida salva e o relatório, sem a lista de partidas", () => {
    state.simulation = { id: 7, is_backtest: false };
    state.overview = { players: [{ player_nickname: "ana" }], teams: [], team_naming: null };

    const html = render();

    expect(html).toContain("HERO");
    expect(html).not.toContain("SKELETON");
    expect(state.listCalls).toBe(0);
  });

  it("fica no esqueleto só enquanto a partida salva ainda não chegou", () => {
    expect(render()).toContain("HERO_SKELETON");
    expect(state.listCalls).toBe(0);
  });
});
