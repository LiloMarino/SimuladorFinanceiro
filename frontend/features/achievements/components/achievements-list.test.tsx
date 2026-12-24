import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import type { Achievement, AchievementCode } from "@/types";
import { AchievementsList } from "./achievements-list";

type Unlock = NonNullable<Achievement["unlock"]>;

const unlockedAt = (day: number, overrides: Partial<Unlock> = {}): Unlock => ({
  unlocked_at: `2026-12-${String(day).padStart(2, "0")}T12:00:00Z`,
  game_date: "2030-01-01",
  simulation_id: 7,
  simulation_name: "Liga de sexta",
  is_new: false,
  ...overrides,
});

const make = (code: AchievementCode, overrides: Partial<Achievement> = {}): Achievement => ({
  code,
  name: `Nome de ${code}`,
  description: "Descrição",
  terms: [],
  icon: "TROPHY",
  category: "FIRST_STEPS",
  secret: false,
  from_candle_challenge: false,
  unlock: null,
  progress: null,
  ...overrides,
});

const goal = (current: string, goalValue = "100") => ({ current, goal: goalValue, unit: "COUNT" as const });

// Primeiros passos: duas desbloqueadas (a de dia 9 é a mais recente) e três bloqueadas em ordem de progresso trocada
const achievements: Achievement[] = [
  make("first_buy", { unlock: unlockedAt(2) }),
  make("first_sale", { unlock: unlockedAt(9, { simulation_id: null, simulation_name: null }) }),
  make("first_fixed_income"),
  make("hands_on", { progress: goal("10") }),
  make("first_candle_read", { progress: goal("80") }),
  make("networth_100k", { category: "WEALTH" }),
  make("excellency", { category: "GOVERNMENT" }),
  make("garage_fund", { category: "FUNDS" }),
  make("monk_patience", { category: "SECRET", secret: true, name: null, description: null }),
];

const explained = make("signed_card", {
  description: "Comece no Auxílio e vire CLT.",
  terms: [
    { text: "Auxílio", term: "welfare" },
    { text: "CLT", term: "clt" },
  ],
});

type RenderOptions = { highlightCodes?: AchievementCode[]; simulationActive?: boolean; list?: Achievement[] };

function render({ highlightCodes, simulationActive = false, list = achievements }: RenderOptions = {}) {
  return renderToStaticMarkup(
    <MemoryRouter>
      <AchievementsList
        achievements={list}
        onRetry={() => undefined}
        simulationActive={simulationActive}
        highlightCodes={highlightCodes}
      />
    </MemoryRouter>,
  );
}

const positionOf = (html: string, code: AchievementCode) => html.indexOf(`id="achievement-${code}"`);

describe("AchievementsList", () => {
  it("agrupa em uma seção por categoria, as do jogo base antes das expansões", () => {
    const html = render();
    const order = ["Primeiros passos", "Patrimônio", "Secretas", "Governo &amp; Política", "Gestoras"].map((name) =>
      html.indexOf(`>${name}`),
    );

    expect(order.every((position) => position > 0)).toBe(true);
    expect(order).toEqual([...order].sort((a, b) => a - b));
    expect(html).not.toContain("Mostrar todas");
    expect(html).not.toContain("Desbloqueadas</");
  });

  it("conta quantas saíram no cabeçalho da seção", () => {
    expect(render()).toContain("2 de 5");
  });

  it("põe as desbloqueadas primeiro, da mais recente, e as bloqueadas da mais perto da meta à mais longe", () => {
    const html = render();
    const sequence = ["first_sale", "first_buy", "first_candle_read", "hands_on", "first_fixed_income"] as const;
    const positions = sequence.map((code) => positionOf(html, code));

    expect(positions.every((position) => position > 0)).toBe(true);
    expect(positions).toEqual([...positions].sort((a, b) => a - b));
  });

  it("mostra a expansão com o emblema, mesmo sem nenhuma conquista desbloqueada", () => {
    const html = render();

    expect(html).toContain("bg-expansion-government");
    expect(html).toContain("bg-fund");
  });

  it("deixa o nome da partida como texto durante a partida e como link no lobby", () => {
    const inMatch = render({ simulationActive: true });
    const inLobby = render({ simulationActive: false });

    expect(inMatch).toContain("Liga de sexta");
    expect(inMatch).not.toContain('href="/match-result/7"');
    expect(inLobby).toContain('href="/match-result/7"');
  });

  it("diz que a partida foi excluída quando a conquista dela ficou sem nome", () => {
    const html = render();

    expect(html).toContain("partida excluída");
    expect(html).not.toContain("no desafio da vela");
  });

  it("diz que veio do desafio da vela quando a conquista dele não tem partida nem nome", () => {
    const list = [
      make("first_candle_read", {
        from_candle_challenge: true,
        unlock: unlockedAt(2, { simulation_id: null, simulation_name: null }),
      }),
    ];
    const html = render({ list });

    expect(html).toContain("no desafio da vela");
    expect(html).not.toContain("partida excluída");
  });

  it("mostra o nome da partida excluída seguido de (excluída), sem link", () => {
    const list = [
      make("first_buy", { unlock: unlockedAt(2, { simulation_id: null, simulation_name: "Liga de sexta" }) }),
    ];
    const html = render({ list });

    expect(html).toContain("Liga de sexta (excluída)");
    expect(html).not.toContain("no desafio da vela");
    expect(html).not.toContain("/match-result/");
  });

  it("mostra a barra de progresso num formato só nas bloqueadas com meta", () => {
    const html = render();

    expect(html).toContain("80 de 100");
    expect(html).not.toContain("Bloqueada</span>");
  });

  it("abre um cartão em cada termo da descrição, sem mudar a frase", () => {
    const html = render({ list: [explained] });
    const triggers = [...html.matchAll(/<button[^>]*data-slot="hover-card-trigger"[^>]*>([^<]*)<\/button>/g)];

    expect(triggers.map(([, term]) => term)).toEqual(["Auxílio", "CLT"]);
    expect(html.replace(/<[^>]*>/g, "")).toContain("Comece no Auxílio e vire CLT.");
  });

  it("marca as conquistas do aviso", () => {
    const html = render({ highlightCodes: ["garage_fund", "first_buy"] });

    expect(html.match(/data-highlighted="true"/g)).toHaveLength(2);
    expect(html).toMatch(/id="achievement-first_buy"[^>]*data-highlighted="true"/);
  });

  it("não marca nenhuma linha sem aviso", () => {
    expect(render()).not.toContain("data-highlighted");
  });

  it("convida a começar quando nada foi desbloqueado", () => {
    const html = render({ list: achievements.map((a) => ({ ...a, unlock: null })), simulationActive: true });

    expect(html).toContain("Nenhuma conquista ainda");
    expect(html).toContain("Ir para Renda variável");
  });
});
