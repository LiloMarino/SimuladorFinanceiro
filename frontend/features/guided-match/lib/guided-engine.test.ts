import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { script } from "../scripts/first-match";
import { recording } from "../scripts/first-match.frames";
import { ok } from "./answers";
import { script as loanScript } from "./fixtures/loan";
import { recording as loanRecording } from "./fixtures/loan.frames";
import { GuidedEngine } from "./guided-engine";
import { recordedResponse } from "./recorded";
import type { GuidedScript } from "./script-types";

const { ticker, cdbUuid, frameOf } = recording;

const orderRefusal = `Este tutorial pede 10 ${ticker} a mercado, com margem, gatilho, alvo e proteção desligados.`;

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

const loanRequest = { amount: Number(loanRecording.amount), term_months: loanRecording.termMonths };

function setupLoan(played: GuidedScript = loanScript) {
  const engine = new GuidedEngine(played, vi.fn());
  const state = () => engine.getSnapshot();
  const post = (path: string, body: unknown) => engine.request(path, { method: "POST", body });
  const get = (path: string) => engine.request(path, { method: "GET", body: undefined });
  const contract = (body: object = loanRequest) => post("/api/credit/loans", body);
  const play = (speed = 1) => post("/api/set-speed", { speed });
  const pauseReason = () => (get("/api/get-simulation-state").body as { pause_reason: string | null }).pause_reason;
  return { engine, state, post, get, contract, play, pauseReason };
}

/** O roteiro de empréstimo com a partida parando sozinha no quadro `cursor`. */
function pausingAt(cursor: number): GuidedScript {
  return {
    ...loanScript,
    frames: loanScript.frames.map((frame, index) => ({
      ...frame,
      routes: frame.routes.map((route) =>
        index === cursor && route.method === "get" && route.path === "/api/get-simulation-state"
          ? { ...route, response: { ...route.response, pause_reason: "CAMPAIGN_OPENED" as const } }
          : route,
      ),
    })),
  };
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
    expect(answer).toEqual({
      status: 409,
      body: { message: orderRefusal },
    });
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
    const answer = { status: 409, body: { message: `Este tutorial pede ${displayMoneyWhole(5000)} neste CDB.` } };
    expect(get("/api/fixed-income/outro-titulo")).toEqual(answer);
    expect(get("/api/fixed-income/outro-titulo/projection?amount=5000")).toEqual(answer);
  });

  it("a quantidade em texto vale a mesma que em número", () => {
    const { post, state } = setup();
    expect(post(`/api/variable-income/${ticker}/orders`, { ...market(10), quantity: "10" }).status).toBe(200);
    expect(state().step).toBe(1);
  });

  it("os campos vazios da boleta não contam, e um preenchido a mais recusa", () => {
    const { post, state } = setup();
    const path = `/api/variable-income/${ticker}/orders`;
    const empty = { amount: "", max_size: false, limit_price: null, trigger_price: undefined };
    for (const extra of [{ limit_price: "20" }, { max_size: true }, { attached_exit: { stop_price: "1" } }]) {
      expect(post(path, { ...market(10), ...extra }).status).toBe(409);
    }
    expect(state().step).toBe(0);
    expect(post(path, { ...market(10), ...empty }).status).toBe(200);
  });

  it("a ordem de outra ação responde com o que o gesto pede", () => {
    const { post } = setup();
    expect(post("/api/variable-income/VALE3/orders", market(10))).toEqual({
      status: 409,
      body: { message: orderRefusal },
    });
  });

  it("a rota de outro gesto responde com o objetivo da vez", () => {
    const { buyStock, post, state } = setup();
    buyStock();
    expect(post(`/api/variable-income/${ticker}/orders`, market(10))).toEqual({
      status: 409,
      body: { message: "Agora o tutorial pede: aplicar parte do caixa em renda fixa." },
    });
    expect(state().step).toBe(1);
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

  it("no quadro comum o pregão dura o da velocidade, com o mínimo nas velocidades altas", () => {
    const { buyStock, post, play, state } = setup();
    buyStock();
    const bought = state().cursor;
    play();
    vi.advanceTimersByTime(899);
    expect(state().cursor).toBe(bought);
    vi.advanceTimersByTime(1);
    expect(state().cursor).toBe(bought + 1);
    post("/api/set-speed", { speed: 1000 });
    vi.advanceTimersByTime(120);
    expect(state().cursor).toBe(bought + 2);
  });

  it("rota sem gravação responde 404", () => {
    const { get, post } = setup();
    expect(get("/api/credit").status).toBe(404);
    expect(post("/api/orders/cancel", {}).status).toBe(404);
  });
});

describe("GuidedEngine com o roteiro de empréstimo", () => {
  beforeEach(() => vi.useFakeTimers());
  afterEach(() => vi.useRealTimers());

  it("joga o roteiro inteiro", () => {
    const { contract, play, get, state } = setupLoan();
    const debt = () => (get("/api/credit").body as { loan_debt: string }).loan_debt;
    const before = debt();
    expect(contract()).toEqual({ status: 204, body: undefined });
    expect(state().cursor).toBe(loanRecording.frameOf.loan);
    expect(Number(debt())).toBeGreaterThan(Number(before));

    play();
    vi.advanceTimersByTime(60_000);
    expect(state().cursor).toBe(loanRecording.frameOf.arrival);
    expect(state().date >= "2019-03-01").toBe(true);
    expect(state().finished).toBe(true);
  });

  it("o quadro de passagem dura o mínimo em qualquer velocidade, e o pause segura", () => {
    const { contract, play, state } = setupLoan();
    contract();
    const contracted = state().cursor;
    play(1);
    vi.advanceTimersByTime(360);
    expect(state().cursor).toBe(contracted + 3);
    play(0);
    vi.advanceTimersByTime(1000);
    expect(state().cursor).toBe(contracted + 3);
    play(10);
    vi.advanceTimersByTime(120);
    expect(state().cursor).toBe(contracted + 4);
  });

  it("o tempo para na pausa que a partida fez e o play continua dela", () => {
    const paused = loanRecording.frameOf.loan + 5;
    const { contract, play, state, pauseReason } = setupLoan(pausingAt(paused));
    contract();
    play();
    expect(pauseReason()).toBeNull();
    vi.advanceTimersByTime(60_000);
    expect(state()).toMatchObject({ cursor: paused, speed: 0 });
    expect(pauseReason()).toBe("CAMPAIGN_OPENED");

    play();
    vi.advanceTimersByTime(120);
    expect(state().cursor).toBe(paused + 1);
    play(0);
    expect(pauseReason()).toBe("HOST");
  });

  it("o gesto pede cada campo, sem olhar o tipo do número", () => {
    const { contract } = setupLoan();
    expect(contract({ ...loanRequest, term_months: 24 }).status).toBe(409);
    expect(contract({ amount: loanRecording.amount }).status).toBe(409);
    expect(contract({ amount: loanRecording.amount, term_months: String(loanRecording.termMonths) }).status).toBe(204);
  });

  it("depois dos objetivos a rota do gesto é recusada", () => {
    const { contract, play } = setupLoan();
    contract();
    play();
    vi.advanceTimersByTime(60_000);
    expect(contract()).toEqual({ status: 409, body: { message: "Os objetivos acabaram." } });
  });

  it("a resposta que o roteiro declara vale no lugar da gravada, e nulo devolve a gravada", () => {
    const answered = (answer: GuidedScript["answers"][number]["answer"]): GuidedScript => ({
      ...loanScript,
      answers: [{ method: "get", path: "/api/credit", answer }],
    });
    expect(setupLoan(answered(({ cursor }) => ok({ cursor }))).get("/api/credit").body).toEqual({ cursor: 0 });
    expect(setupLoan(answered(() => null)).get("/api/credit").body).toEqual(setupLoan().get("/api/credit").body);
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
