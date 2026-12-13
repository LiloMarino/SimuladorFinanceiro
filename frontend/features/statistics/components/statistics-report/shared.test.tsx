import { renderToStaticMarkup } from "react-dom/server";
import { beforeEach, describe, expect, it, vi } from "vitest";

// O esqueleto da aba lê só a partida salva do relatório; a lista de partidas fica de fora
const state = vi.hoisted(() => ({
  simulation: undefined as unknown,
  requestedIds: [] as (number | undefined)[],
  listCalls: 0,
}));

vi.mock("@/shared/hooks/queries/useSimulationList", () => ({
  useSimulationList: () => {
    state.listCalls += 1;
    return { data: undefined };
  },
}));
vi.mock("../../hooks/queries/useSavedSimulation", () => ({
  useSavedSimulation: (simulationId: number | undefined) => {
    state.requestedIds.push(simulationId);
    return { data: state.simulation };
  },
}));

import { TabStatus } from "./shared";

function render(simulationIds: number[]) {
  return renderToStaticMarkup(<TabStatus loading title="o Geral" simulationIds={simulationIds} />);
}

describe("TabStatus", () => {
  beforeEach(() => {
    state.simulation = undefined;
    state.requestedIds = [];
    state.listCalls = 0;
  });

  it("pede a partida salva do relatório de uma partida só", () => {
    render([7]);

    expect(state.requestedIds).toEqual([7]);
    expect(state.listCalls).toBe(0);
  });

  it("não pede partida nenhuma quando o relatório junta várias", () => {
    render([7, 9]);

    expect(state.requestedIds).toEqual([undefined]);
    expect(state.listCalls).toBe(0);
  });

  it("mostra o esqueleto de equipes quando a partida é em equipes", () => {
    state.simulation = { id: 7, player_grouping: "TEAMS" };

    expect(render([7])).toContain('aria-busy="true"');
  });

  it("mostra o esqueleto comum quando a partida é individual", () => {
    state.simulation = { id: 7, player_grouping: "INDIVIDUAL" };

    expect(render([7])).not.toContain('aria-busy="true"');
  });
});
