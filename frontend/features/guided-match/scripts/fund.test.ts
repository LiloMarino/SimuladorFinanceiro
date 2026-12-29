import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { GuidedEngine } from "../lib/guided-engine";
import { script } from "./fund";
import { recording } from "./fund.frames";

const { fundId, fundName, fundTicker, stock, stockQuantity, cdbUuid, frameOf } = recording;
const fundUrl = `/api/funds/${fundId}`;
const projection = `/api/fixed-income/${cdbUuid}/projection?amount=${recording.investAmount}`;

/** As rotas que as telas do roteiro leem na carteira pessoal. */
const personalRoutes = [
  "/api/get-simulation-state",
  "/api/simulation/status",
  "/api/simulation/players",
  "/api/simulation/settings",
  "/api/settings",
  "/api/session/me",
  "/api/pending",
  "/api/portfolio",
  `/api/portfolio/${stock}`,
  "/api/portfolio/history",
  "/api/portfolio/dividends",
  "/api/funds",
  "/api/funds/accounts",
  "/api/ventures/mine",
  "/api/ventures/offers",
  "/api/ventures/offers/summary",
  "/api/funds/closed",
  "/api/funds/leverage-rules",
  "/api/variable-income",
  `/api/variable-income/${stock}`,
  "/api/fixed-income",
  `/api/fixed-income/${cdbUuid}`,
  projection,
];
/** As da página da gestora, que passam a existir com a fundação. */
const fundRoutes = [fundUrl, `${fundUrl}/strategy`, "/api/strategies?fund=true"];
/** As lidas operando pela gestora. */
const fundAccountRoutes = [
  "/api/portfolio",
  `/api/portfolio/${stock}`,
  "/api/treasury/positions",
  "/api/credit",
  projection,
];

function setup() {
  const engine = new GuidedEngine(script, vi.fn());
  const state = () => engine.getSnapshot();
  const send = (method: string, path: string, body?: unknown, account?: number) =>
    engine.request(path, { method, body, account });
  const get = (path: string, account?: number) => send("GET", path, undefined, account);
  const found = () =>
    send("POST", "/api/funds", {
      name: fundName,
      ticker: fundTicker,
      management_fee: recording.managementFee,
      performance_fee: recording.performanceFee,
      risk_type: "CONSERVATIVE",
    });
  const contribute = (cash: string = recording.contribution) =>
    send("POST", `${fundUrl}/contributions`, { cash, stocks: [] });
  const distribute = () => send("PUT", `${fundUrl}/distribution`, { distribution_rate: recording.distributionRate });
  const order = { type: "market", action: "buy", quantity: stockQuantity, leveraged: false };
  const application = { quantity: recording.investAmount };
  const buy = () => send("POST", `/api/variable-income/${stock}/orders`, order, fundId);
  const buyPersonal = () => send("POST", `/api/variable-income/${stock}/orders`, order);
  const invest = () => send("POST", `/api/fixed-income/${cdbUuid}/buy`, application, fundId);
  const investPersonal = () => send("POST", `/api/fixed-income/${cdbUuid}/buy`, application);
  const offer = (quotas: number = recording.offerQuotas) => send("POST", `${fundUrl}/offer`, { quotas });
  const issue = (quotas: number = recording.issuanceQuotas) => send("POST", `${fundUrl}/issuance`, { quotas });
  /** Aperta o play e deixa o tempo andar até parar. */
  const play = () => {
    send("POST", "/api/set-speed", { speed: 1 });
    vi.runAllTimers();
  };
  return {
    state,
    send,
    get,
    found,
    contribute,
    distribute,
    buy,
    buyPersonal,
    invest,
    investPersonal,
    offer,
    issue,
    play,
  };
}

type Game = ReturnType<typeof setup>;

/** Os gestos do jogador, um por objetivo, com o quadro em que cada um fecha. */
const walk: { cursor: number; act: (game: Game) => void }[] = [
  { cursor: frameOf.founded, act: (game) => game.found() },
  { cursor: frameOf.contributed, act: (game) => game.contribute() },
  { cursor: frameOf.distribution, act: (game) => game.distribute() },
  { cursor: frameOf.purchase, act: (game) => game.buy() },
  { cursor: frameOf.investment, act: (game) => game.invest() },
  { cursor: frameOf.offer, act: (game) => game.offer() },
  { cursor: frameOf.year, act: (game) => game.play() },
  { cursor: frameOf.year, act: (game) => game.get(`${fundUrl}/months`) },
  { cursor: frameOf.issuance, act: (game) => game.issue() },
  { cursor: frameOf.end, act: (game) => game.play() },
];

const refused = (answer: { status: number; body?: unknown }, reason: RegExp) => {
  expect(answer.status).toBe(409);
  expect((answer.body as { message: string }).message).toMatch(reason);
};

describe("roteiro da gestora", () => {
  beforeEach(() => vi.useFakeTimers());
  afterEach(() => vi.useRealTimers());

  it("joga da fundação à emissão vendida, objetivo por objetivo", () => {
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
    refused(game.contribute(), /Agora o tutorial pede/);
    expect(game.state().cursor).toBe(0);

    game.found();
    refused(game.contribute("50000.00"), /R\$\s100\.000 em caixa/);
    game.contribute();
    game.distribute();
    // A ordem do roteiro sai da conta da gestora
    refused(game.buyPersonal(), /pela conta da/);
    expect(game.state()).toMatchObject({ step: 3, cursor: frameOf.distribution });

    game.buy();
    refused(game.investPersonal(), /pela conta da/);
    game.invest();
    refused(game.offer(100), /oferta de 200 cotas/);
    game.offer();
    refused(game.send("DELETE", `${fundUrl}/offer`), /5 pregões/);
    game.play();
    game.get(`${fundUrl}/months`);
    refused(game.issue(60), /emissão de 600 cotas/);
    refused(game.send("POST", `${fundUrl}/issuance/subscription-preview`, { quotas: 10 }), /sem comprar/);
    refused(game.send("POST", `${fundUrl}/issuance/subscriptions`, { quotas: 10 }), /sem comprar/);
    expect(game.state()).toMatchObject({ step: 8, cursor: frameOf.year });
  });

  it("o tempo espera o objetivo de gesto", () => {
    const game = setup();
    game.play();
    expect(game.state()).toMatchObject({ cursor: 0, blocked: script.objectives[0]?.holdTime });
  });

  it("a carteira da gestora e a pessoal respondem cada uma com o seu caixa", () => {
    const game = setup();
    const cash = (account?: number) => Number((game.get("/api/portfolio", account).body as { cash: string }).cash);
    for (const { act } of walk.slice(0, 4)) act(game);
    expect(cash()).toBe(100_000);
    expect(cash(fundId)).toBeLessThan(100_000 - cash(fundId));
  });

  it("a prévia dirigida e a cotação do resgate são recusadas até existir o que cotar", () => {
    const game = setup();
    const directed = () => game.get(`${fundUrl}/directed-issuance/preview?quotas=1`);
    const redemption = (account?: number) => game.get(`/api/fixed-income/${cdbUuid}/redemption`, account);

    game.found();
    refused(directed(), /PL por cota/);
    refused(redemption(fundId), /posição/);

    for (const { act } of walk.slice(1)) {
      act(game);
      expect(directed().status).toBe(200);
      refused(redemption(), /posição/);
    }
    expect(redemption(fundId).status).toBe(200);
  });

  it("toda rota que as telas leem tem resposta da fundação à emissão", () => {
    const game = setup();
    const unanswered = () => {
      const founded = game.state().cursor >= frameOf.founded;
      return [
        ...personalRoutes.filter((route) => game.get(route).status !== 200),
        ...(founded ? fundRoutes.filter((route) => game.get(route).status !== 200) : []),
        ...(founded ? fundAccountRoutes.filter((route) => game.get(route, fundId).status !== 200) : []),
      ];
    };

    for (const { act } of walk) {
      expect(unanswered()).toEqual([]);
      act(game);
    }
    expect(unanswered()).toEqual([]);
    expect(game.get(`${fundUrl}/issuance/preview?quotas=${recording.issuanceQuotas}`).status).toBe(200);
  });
});
