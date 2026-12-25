import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { GuidedEngine } from "../lib/guided-engine";
import { script } from "./election";
import { recording } from "./election.frames";

const { party, promise, eventGroup, contribution, frameOf } = recording;

const founding = {
  name: party.name,
  abbr: party.abbr,
  color: party.color,
  // A ordem das bandeiras é a dos cliques do jogador
  flags: [...party.flags].reverse(),
  contribution: "0",
  congress: "0.00",
};
const promises = { promises: [promise] };
const event = { action: "EVENT", group: eventGroup, rival_id: null };

/** As rotas que as telas do roteiro leem de quem já tem partido. */
const memberRoutes = [
  "/api/simulation/status",
  "/api/settings",
  "/api/session/me",
  "/api/simulation/players",
  "/api/portfolio",
  "/api/pending",
  "/api/government",
  "/api/government/status",
  "/api/government/election",
  "/api/government/campaign",
  "/api/government/campaign/history",
  "/api/government/promises",
];

function setup() {
  const engine = new GuidedEngine(script, vi.fn());
  const state = () => engine.getSnapshot();
  const send = (method: string, path: string, body: unknown) => engine.request(path, { method, body });
  const get = (path: string) => engine.request(path, { method: "GET", body: undefined });
  const found = (body: object = founding) => send("POST", "/api/government/parties", body);
  const announce = (body: object = promises) => send("PUT", "/api/government/promises", body);
  const campaign = (body: object = event) => send("POST", "/api/government/campaign/actions", body);
  const contribute = (amount: string = contribution) => send("POST", "/api/government/runoff/contribution", { amount });
  /** Aperta o play e deixa o tempo andar até parar. */
  const play = () => {
    send("POST", "/api/set-speed", { speed: 1 });
    vi.runAllTimers();
  };
  const pauseReason = () => (get("/api/get-simulation-state").body as { pause_reason: string | null }).pause_reason;
  return { state, send, get, found, announce, campaign, contribute, play, pauseReason };
}

describe("roteiro da eleição", () => {
  beforeEach(() => vi.useFakeTimers());
  afterEach(() => vi.useRealTimers());

  it("joga do partido à posse, objetivo por objetivo", () => {
    const game = setup();
    const { state } = game;
    const done = (step: number, cursor: number) => {
      expect(state()).toMatchObject({ step, cursor, speed: 0 });
      expect(state().notice?.text).not.toMatch(/undefined|NaN|null/);
    };

    expect(game.found().status).toBe(204);
    done(1, frameOf.founding);
    expect(game.announce().status).toBe(204);
    done(2, frameOf.promise);
    game.play();
    done(3, frameOf.firstFund);
    expect(game.campaign().status).toBe(200);
    done(4, frameOf.event);
    game.play();
    done(5, frameOf.augustPoll);
    game.get("/api/government/map");
    done(6, frameOf.augustPoll);

    // A partida para sozinha no resultado do 1º turno, antes de o objetivo fechar
    game.play();
    expect(state()).toMatchObject({ step: 6, cursor: frameOf.firstRound });
    expect(game.pauseReason()).toBe("FIRST_ROUND_RESULT");
    game.play();
    done(7, frameOf.runoffPoll);

    expect(game.contribute().status).toBe(204);
    done(8, frameOf.contribution);
    game.play();
    expect(state()).toMatchObject({ step: 8, cursor: frameOf.runoff });
    expect(game.pauseReason()).toBe("RUNOFF_RESULT");
    game.play();
    done(9, frameOf.inauguration);

    expect(state().finished).toBe(true);
    expect(script.finish()).not.toMatch(/undefined|NaN|null/);
    for (const objective of script.objectives) {
      expect(`${objective.hint} ${objective.hintInfo} ${objective.summary()}`).not.toMatch(/NaN|null/);
    }
  });

  it("recusa o gesto que foge do roteiro, sem mexer no quadro", () => {
    const game = setup();
    const refused = (answer: { status: number; body?: unknown }, reason: RegExp) => {
      expect(answer.status).toBe(409);
      expect((answer.body as { message: string }).message).toMatch(reason);
    };

    refused(game.found({ ...founding, flags: ["FREE_MARKET", "STABILITY", "DEVELOPMENT"] }), /Este tutorial pede/);
    refused(game.found({ ...founding, contribution: "100" }), /sem contribuição/);
    refused(game.announce(), /Agora o tutorial pede/);
    expect(game.state().cursor).toBe(0);

    game.found();
    refused(game.announce({ promises: [{ ...promise, target: "0.03" }] }), /uma promessa só/);
    game.announce();
    game.play();
    refused(game.campaign({ ...event, group: "RETIREES" }), /um evento para/);
    refused(game.campaign({ ...event, action: "TV", group: null }), /um evento para/);
    game.campaign();
    game.play();
    game.get("/api/government/map");
    game.play();
    game.play();
    refused(game.contribute("100"), /a contribuição de/);
    expect(game.state()).toMatchObject({ step: 7, cursor: frameOf.runoffPoll });
  });

  it("o tempo espera o objetivo de gesto", () => {
    const game = setup();
    game.play();
    expect(game.state()).toMatchObject({ cursor: 0, blocked: script.objectives[0]?.holdTime });
  });

  it("a prévia da promessa do roteiro é a gravada, e a de outro rascunho vem sem número", () => {
    const game = setup();
    game.found();
    const preview = (body: object) =>
      (game.send("POST", "/api/government/promises/preview", body).body as { items: unknown[] }).items;
    expect(preview(promises)).toHaveLength(1);
    expect(preview({ promises: [] })).toHaveLength(0);
    expect(preview({ promises: [{ ...promise, target: "0.02" }] })).toHaveLength(0);
  });

  it("toda rota que as telas leem tem resposta do partido à posse", () => {
    const game = setup();
    const unanswered = () => memberRoutes.filter((route) => game.get(route).status !== 200);
    game.found();
    expect(unanswered()).toEqual([]);
    game.announce();
    game.play();
    game.campaign();
    game.play();
    // O mapa cumpre o objetivo de leitura, então é lido na vez dele
    expect(game.get("/api/government/map").status).toBe(200);
    game.play();
    game.play();
    game.contribute();
    game.play();
    game.play();
    expect(unanswered()).toEqual([]);
  });
});
