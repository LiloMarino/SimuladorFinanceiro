import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { script } from "../scripts/first-match";
import { recording } from "../scripts/first-match.frames";
import { GuidedEngine } from "./guided-engine";
import { recordedResponse } from "./recorded";

const { ticker, cdbUuid, frameOf } = recording;

const buy = (quantity: number | string) => ({ action: "buy", quantity, leveraged: false });
const market = (quantity: number) => ({ type: "market", action: "buy", quantity, leveraged: false });

function setup() {
  const onRoomMatch = vi.fn();
  const engine = new GuidedEngine(script, onRoomMatch);
  const state = () => engine.getSnapshot();
  const post = (path: string, body: unknown) => engine.request(path, { method: "POST", body });
  const get = (path: string) => engine.request(path, { method: "GET", body: undefined });
  const buyStock = () => post(`/api/variable-income/${ticker}/orders`, market(10));
  const invest = (quantity = "5000") => post(`/api/fixed-income/${cdbUuid}/buy`, { quantity });
  const play = () => post("/api/set-speed", { speed: 1 });
  const runDays = (days: number) => vi.advanceTimersByTime(days * 1000);
  return { engine, onRoomMatch, state, post, get, buyStock, invest, play, runDays };
}

describe("GuidedEngine", () => {
  beforeEach(() => vi.useFakeTimers());
  afterEach(() => vi.useRealTimers());

  it("responde a leitura com query string pelo quadro em cena", () => {
    const { get, buyStock } = setup();
    const projection = `/api/fixed-income/${cdbUuid}/projection`;
    expect(get(`${projection}?amount=5000`).status).toBe(200);
    expect(get(`${projection}?amount=123`).status).toBe(200);

    const before = get("/api/portfolio").body as { cash: string };
    buyStock();
    const after = get("/api/portfolio").body as { cash: string };
    expect(Number(after.cash)).toBeLessThan(Number(before.cash));
  });

  it("a compra do roteiro avança o quadro, cumpre o objetivo e pausa", () => {
    const { buyStock, state } = setup();
    const answer = buyStock();
    expect(answer.status).toBe(200);
    expect(state().cursor).toBe(frameOf.purchase);
    expect(state().step).toBe(1);
    expect(state().pausedByObjective).toBe(true);
    expect(state().notice?.objectiveId).toBe("buy-stock");
  });

  it("a compra de outra quantidade é recusada com o motivo e não mexe no quadro", () => {
    const { post, state } = setup();
    const answer = post(`/api/variable-income/${ticker}/orders`, market(9));
    expect(answer).toEqual({ status: 409, body: { message: `Este tutorial pede 10 ${ticker}.` } });
    expect(state().cursor).toBe(0);
    expect(state().step).toBe(0);
  });

  it("a prévia da ordem do roteiro é igual à gravada", () => {
    const { post } = setup();
    const path = `/api/variable-income/${ticker}/order-preview`;
    const recorded = recordedResponse(script.frames, 0, "/api/variable-income/{asset}/order-preview", path);
    const answer = post(path, buy(10));
    expect(answer.status).toBe(200);
    const numbers = (preview: object) =>
      Object.fromEntries(
        Object.entries(preview).map(([key, value]) => [key, value === null ? null : Number(Number(value).toFixed(8))]),
      );
    expect(numbers(answer.body as object)).toEqual(numbers(recorded ?? {}));
  });

  it("a prévia acompanha o que o jogador digita, sem recusar", () => {
    const { post } = setup();
    const preview = (body: object) => {
      const answer = post(`/api/variable-income/${ticker}/order-preview`, body);
      expect(answer.status).toBe(200);
      return answer.body;
    };
    expect(preview({ action: "buy", quantity: null, leveraged: false })).toMatchObject({
      quantity: "0",
      total: "0.00",
      cash_after: "10000.00",
      held_after: "0",
    });
    expect(preview(buy(9))).toMatchObject({ quantity: "9", total: "202.95", cash_after: "9797.05" });
    expect(preview({ action: "buy", amount: "100", leveraged: false })).toMatchObject({ quantity: "4" });
    expect(preview({ action: "buy", max_size: true, leveraged: false })).toMatchObject({ quantity: "443" });
    expect(preview({ action: "sell", quantity: null, leveraged: false })).toMatchObject({ max_quantity: "0" });
  });

  it("a aplicação com outro valor é recusada", () => {
    const { buyStock, invest, state } = setup();
    buyStock();
    expect(invest("4000")).toEqual({
      status: 409,
      body: { message: `Este tutorial pede ${displayMoneyWhole(5000)} neste CDB.` },
    });
    expect(state().step).toBe(1);
    expect(invest().status).toBe(204);
    expect(state().cursor).toBe(frameOf.investment);
    expect(state().step).toBe(2);
  });

  it("a conferência da aplicação recusa o valor errado sem mexer no quadro", () => {
    const { engine, buyStock, state } = setup();
    const path = `/api/fixed-income/${cdbUuid}/buy`;
    buyStock();
    expect(engine.check(path, { method: "POST", body: { quantity: "4000" } })).toBe(
      `Este tutorial pede ${displayMoneyWhole(5000)} neste CDB.`,
    );
    expect(engine.check(path, { method: "POST", body: { quantity: "5000" } })).toBeNull();
    expect(engine.check("/api/portfolio", { method: "GET", body: undefined })).toBeNull();
    expect(state().step).toBe(1);
  });

  it("outro título de renda fixa responde com o motivo", () => {
    const { get } = setup();
    expect(get("/api/fixed-income/outro-titulo").status).toBe(409);
  });

  it("o tempo só anda depois da compra e para no quadro anterior à aplicação", () => {
    const { play, state, buyStock, runDays } = setup();
    play();
    expect(state().speed).toBe(0);
    expect(state().blocked).toContain("compre");

    buyStock();
    play();
    runDays(30);
    expect(state().cursor).toBe(frameOf.investment - 1);
    expect(state().speed).toBe(0);
  });

  it("virar o mês cumpre o objetivo de tempo e pausa", () => {
    const { buyStock, invest, play, state, runDays } = setup();
    buyStock();
    invest();
    play();
    expect(state().notice).toBeNull();
    runDays(60);
    expect(state().cursor).toBe(frameOf.monthTurn);
    expect(state().step).toBe(3);
    expect(state().speed).toBe(0);
    expect(state().pausedByObjective).toBe(true);
  });

  it("abrir a rentabilidade cumpre o último objetivo e encerra o roteiro", () => {
    const onFinished = vi.fn();
    const engine = new GuidedEngine(script, vi.fn(), onFinished);
    engine.request(`/api/variable-income/${ticker}/orders`, { method: "POST", body: market(10) });
    engine.request(`/api/fixed-income/${cdbUuid}/buy`, { method: "POST", body: { quantity: "5000" } });
    engine.request("/api/set-speed", { method: "POST", body: { speed: 1 } });
    vi.advanceTimersByTime(60_000);
    engine.request(`/api/statistics/returns?simulation_ids=${recording.simulationId}`, {
      method: "GET",
      body: undefined,
    });
    expect(engine.getSnapshot().finished).toBe(true);
    expect(onFinished).toHaveBeenCalledOnce();
  });

  it("aperte o play depois do cartão limpa o aviso", () => {
    const { buyStock, play, state } = setup();
    buyStock();
    play();
    expect(state().notice).toBeNull();
    expect(state().pausedByObjective).toBe(false);
  });

  it("o play fecha o cartão mesmo quando o tempo espera o objetivo", () => {
    const { buyStock, invest, play, state, runDays } = setup();
    buyStock();
    invest();
    play();
    runDays(60);
    play();
    expect(state().speed).toBe(0);
    expect(state().notice).toBeNull();
    expect(state().blocked).toContain("Estatísticas");
  });

  it("o aviso de partida iniciada na sala encerra o tutorial e os demais avisos da partida não chegam", () => {
    const { engine, onRoomMatch } = setup();
    expect(engine.acceptsRealtime("portfolio_update")).toBe(false);
    expect(onRoomMatch).not.toHaveBeenCalled();
    expect(engine.acceptsRealtime("simulation_started")).toBe(true);
    expect(onRoomMatch).toHaveBeenCalledOnce();
  });

  it("rota sem gravação responde 404", () => {
    const { get, post } = setup();
    expect(get("/api/credit").status).toBe(404);
    expect(post("/api/orders/cancel", {}).status).toBe(404);
  });
});

describe("roteiro da primeira partida", () => {
  it("tem quadros para cada objetivo, em ordem crescente", () => {
    const frames = script.objectives.flatMap((objective) => {
      const { trigger } = objective;
      return trigger.kind === "visit" ? [] : [trigger.frame];
    });
    expect(frames).toEqual([...frames].sort((a, b) => a - b));
    expect(Math.max(...frames)).toBeLessThan(script.frames.length);
    expect(new Set(script.objectives.map((objective) => objective.id)).size).toBe(script.objectives.length);
  });

  it("cada objetivo traz o texto do cartão e a linha de resumo", () => {
    for (const objective of script.objectives) {
      expect(objective.completed().length).toBeGreaterThan(10);
      expect(objective.summary().length).toBeGreaterThan(5);
      expect(objective.pointers.length).toBeGreaterThan(0);
    }
  });
});
