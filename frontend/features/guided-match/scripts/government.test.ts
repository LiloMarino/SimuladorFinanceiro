import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { GuidedEngine } from "../lib/guided-engine";
import { script } from "./government";
import { recording } from "./government.frames";

const { kind, steps, ally, reelectionPromise, frameOf } = recording;

const [firstStep, secondStep] = steps;
const promises = { promises: [reelectionPromise] };

/** As rotas que as telas do roteiro leem de quem governa. */
const governingRoutes = [
  "/api/simulation/status",
  "/api/settings",
  "/api/session/me",
  "/api/simulation/players",
  "/api/portfolio",
  "/api/pending",
  "/api/government",
  "/api/government/status",
  "/api/government/election",
  "/api/government/promises",
  "/api/government/base",
  "/api/government/budget",
  "/api/government/balances",
  "/api/government/state-companies",
  "/api/government/sovereign-fund",
];

function setup() {
  const engine = new GuidedEngine(script, vi.fn());
  const state = () => engine.getSnapshot();
  const send = (method: string, path: string, body: unknown) => engine.request(path, { method, body });
  const get = (path: string) => engine.request(path, { method: "GET", body: undefined });
  const propose = (value: string = firstStep) => send("POST", "/api/government/measures", { kind, value });
  const deal = (blocKey: number = ally.key) => send("POST", "/api/government/deals", { bloc_key: blocKey });
  const announce = (body: object = promises) => send("PUT", "/api/government/promises", body);
  /** Aperta o play e deixa o tempo andar até parar. */
  const play = () => {
    send("POST", "/api/set-speed", { speed: 1 });
    vi.runAllTimers();
  };
  const pauseReason = () => (get("/api/get-simulation-state").body as { pause_reason: string | null }).pause_reason;
  return { state, send, get, propose, deal, announce, play, pauseReason };
}

type Game = ReturnType<typeof setup>;

/** Os gestos do jogador, um por objetivo, com o quadro em que cada um fecha. */
const walk: { cursor: number; act: (game: Game) => void }[] = [
  { cursor: frameOf.measure, act: (game) => game.propose() },
  { cursor: frameOf.measure, act: (game) => game.get("/api/government/base") },
  { cursor: frameOf.deal, act: (game) => game.deal() },
  { cursor: frameOf.answer, act: (game) => game.play() },
  { cursor: frameOf.firstVote, act: (game) => game.play() },
  { cursor: frameOf.firstEffect, act: (game) => game.play() },
  { cursor: frameOf.second, act: (game) => game.propose(secondStep) },
  { cursor: frameOf.secondEffect, act: (game) => game.play() },
  { cursor: frameOf.reading, act: (game) => game.play() },
  { cursor: frameOf.reading, act: (game) => game.get("/api/government/balances") },
  { cursor: frameOf.reading, act: (game) => game.get("/api/government/budget") },
  { cursor: frameOf.campaign, act: (game) => game.play() },
  { cursor: frameOf.reelectionPromise, act: (game) => game.announce() },
  {
    cursor: frameOf.runoffPoll,
    // A partida para sozinha no resultado do 1º turno, antes de o objetivo fechar
    act: (game) => {
      game.play();
      expect(game.state()).toMatchObject({ cursor: frameOf.firstRound });
      expect(game.pauseReason()).toBe("FIRST_ROUND_RESULT");
      game.play();
    },
  },
  { cursor: frameOf.runoff, act: (game) => game.play() },
  { cursor: frameOf.termEnd, act: (game) => game.play() },
];

describe("roteiro do governo", () => {
  beforeEach(() => vi.useFakeTimers());
  afterEach(() => vi.useRealTimers());

  it("joga da posse ao fim do mandato, objetivo por objetivo", () => {
    const game = setup();
    expect(walk).toHaveLength(script.objectives.length);

    for (const [index, { cursor, act }] of walk.entries()) {
      act(game);
      expect(game.state()).toMatchObject({ step: index + 1, cursor, speed: 0 });
      expect(game.state().notice?.text).not.toMatch(/undefined|NaN|null/);
    }

    expect(game.state().finished).toBe(true);
    expect(script.finish()).not.toMatch(/undefined|NaN|null/);
    for (const objective of script.objectives) {
      const texts = [objective.title, objective.hint, objective.hintInfo ?? "", objective.summary()];
      const balloons = objective.pointers.map((pointer) => pointer.balloon);
      expect([...texts, ...balloons].join(" ")).not.toMatch(/undefined|NaN|null/);
    }
  });

  it("recusa o gesto que foge do roteiro, sem mexer no quadro", () => {
    const game = setup();
    const refused = (answer: { status: number; body?: unknown }, reason: RegExp) => {
      expect(answer.status).toBe(409);
      expect((answer.body as { message: string }).message).toMatch(reason);
    };

    refused(game.propose(secondStep), /auxílio em 2% do PIB/);
    refused(game.deal(), /Agora o tutorial pede/);
    refused(game.announce(), /Agora o tutorial pede/);
    expect(game.state().cursor).toBe(0);

    game.propose();
    game.get("/api/government/base");
    refused(game.deal(-1), /o acordo com a/);
    refused(game.propose(secondStep), /Agora o tutorial pede/);
    expect(game.state()).toMatchObject({ step: 2, cursor: frameOf.measure });
  });

  it("o tempo espera o objetivo de gesto", () => {
    const game = setup();
    game.play();
    expect(game.state()).toMatchObject({ cursor: 0, blocked: script.objectives[0]?.holdTime });
  });

  it("a prévia de cada medida é a gravada, e a de outro valor é recusada", () => {
    const game = setup();
    const preview = (value: string) => game.send("POST", "/api/government/measures/preview", { kind, value });
    const title = (value: string) => (preview(value).body as { title: string }).title;
    expect(title(firstStep)).toContain("2% do PIB");
    expect(title(secondStep)).toContain("2,5% do PIB");
    expect(preview("0.03").status).toBe(409);
  });

  it("toda rota que as telas leem tem resposta da posse ao fim do mandato", () => {
    const game = setup();
    const unanswered = () => governingRoutes.filter((route) => game.get(route).status !== 200);

    // Cada leitura fica antes do gesto: a rota de um objetivo de tela o cumpre ao ser lida
    for (const { act } of walk) {
      const objective = script.objectives[game.state().step];
      if (objective?.trigger.kind !== "visit") expect(unanswered()).toEqual([]);
      act(game);
    }
    expect(unanswered()).toEqual([]);
  });
});
