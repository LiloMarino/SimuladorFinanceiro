import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { Achievement, AchievementCode } from "@/types";
import { AchievementsSidePanel } from "./achievements-side-panel";

const unlock = (simulationId: number | null): NonNullable<Achievement["unlock"]> => ({
  unlocked_at: "2026-12-02T12:00:00Z",
  game_date: "2030-01-01",
  simulation_id: simulationId,
  simulation_name: null,
  is_new: false,
});

const make = (code: AchievementCode, category: Achievement["category"], overrides: Partial<Achievement> = {}) =>
  ({
    code,
    name: `Nome de ${code}`,
    description: "Descrição",
    terms: [],
    icon: "TROPHY",
    category,
    secret: false,
    from_candle_challenge: false,
    unlock: null,
    progress: null,
    ...overrides,
  }) satisfies Achievement;

const withProgress = (current: string) => ({ progress: { current, goal: "100", unit: "COUNT" as const } });

// O código se repete de propósito: o painel só conta e lista por categoria
const many = (count: number, category: Achievement["category"], unlocked: number) =>
  Array.from({ length: count }, (_, index) =>
    make("first_buy", category, index < unlocked ? { unlock: unlock(7) } : {}),
  );

function render(list: Achievement[], currentSimulationId?: number) {
  return renderToStaticMarkup(<AchievementsSidePanel achievements={list} currentSimulationId={currentSimulationId} />);
}

describe("AchievementsSidePanel", () => {
  it("põe o número principal só com o jogo base e as expansões ao lado", () => {
    const html = render([...many(62, "MARKET", 12), ...many(12, "GOVERNMENT", 2), ...many(10, "FUNDS", 0)]);

    expect(html).toContain("12");
    expect(html).toContain(" de 62");
    expect(html).toContain("+2");
    expect(html).toContain("de 22 nas expansões");
  });

  it("conta nesta partida as de qualquer categoria, fora do número principal", () => {
    const html = render([...many(3, "MARKET", 1), ...many(2, "GOVERNMENT", 2)], 7);

    expect(html).toContain("3 nesta partida");
  });

  it("não fala de partida fora dela", () => {
    expect(render(many(3, "MARKET", 1))).not.toContain("nesta partida");
  });

  it("lista em 'Perto de desbloquear' só quem passou de um quarto da meta, no máximo três, da mais adiantada", () => {
    const html = render([
      make("hands_on", "FIRST_STEPS", withProgress("24")),
      make("doubled_capital", "WEALTH", withProgress("25")),
      make("networth_100k", "WEALTH", withProgress("90")),
      make("networth_1m", "WEALTH", withProgress("60")),
      make("networth_1b", "WEALTH", withProgress("40")),
      make("many_baskets", "WEALTH", withProgress("30")),
    ]);

    const names = ["networth_100k", "networth_1m", "networth_1b"].map((code) => html.indexOf(`Nome de ${code}`));
    expect(names.every((position) => position > 0)).toBe(true);
    expect(names).toEqual([...names].sort((a, b) => a - b));
    expect(html).not.toContain("Nome de many_baskets");
    expect(html).not.toContain("Nome de doubled_capital");
    expect(html).not.toContain("Nome de hands_on");
  });

  it("troca o bloco por uma dica quando nenhuma chegou a um quarto", () => {
    const html = render([make("hands_on", "FIRST_STEPS", withProgress("10"))]);

    expect(html).toContain("Ainda nada pela metade");
  });

  it("monta o índice com uma linha por categoria e o placar de cada uma", () => {
    const html = render([...many(9, "FIRST_STEPS", 6), ...many(4, "GOVERNMENT", 1)]);

    expect(html).toContain("6/9");
    expect(html).toContain("1/4");
    expect(html).toContain("Expansões");
  });
});
