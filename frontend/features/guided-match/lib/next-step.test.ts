import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { displayMoney } from "@/shared/lib/utils/display";
import { script } from "../scripts/first-match";
import { recording } from "../scripts/first-match.frames";
import { GuidedEngine } from "./guided-engine";
import { CLOSE_DIALOG, nextStep, type TargetState } from "./next-step";

const { ticker, cdbUuid } = recording;

/** Os alvos ao alcance numa tela, cada um com o que mostra. */
type Page = { pathname: string; targets: Record<string, TargetState> };

const button: TargetState = { value: null, checked: false };
const marked: TargetState = { value: null, checked: true };
const field = (value: string): TargetState => ({ value, checked: false });

/** O que está em toda tela: o menu e o topo. */
const chrome = {
  play: button,
  speed: button,
  "menu:variable-income": button,
  "menu:fixed-income": button,
  "menu:statistics": button,
};

const page = (pathname: string, targets: Page["targets"] = {}): Page => ({
  pathname,
  targets: { ...chrome, ...targets },
});

const home = page("/portfolio");
const stockList = page("/variable-income", { [`row:${ticker}`]: button });
const offerList = page("/fixed-income", { [`row:${cdbUuid}`]: button, "offer-filters": button });

/** A boleta de compra a mercado em quantidade, com o que o caso trocar. */
const stockTicket = (targets: Page["targets"] = {}) =>
  page(`/variable-income/${ticker}`, {
    "order-buy": marked,
    "order-market": marked,
    "order-trigger": button,
    "order-quantity-mode": marked,
    "order-margin": button,
    "order-exit": button,
    "order-size": field(""),
    "order-submit": button,
    ...targets,
  });

const cdbTicket = (amount: string) =>
  page(`/fixed-income/${cdbUuid}`, { "invest-tab": marked, "invest-amount": field(amount), "invest-submit": button });

const statistics = (tab: "overview" | "returns") =>
  page("/statistics", {
    "tab:overview": tab === "overview" ? marked : button,
    "tab:returns": tab === "returns" ? marked : button,
  });

function setup() {
  const engine = new GuidedEngine(script, vi.fn());
  const post = (path: string, body: unknown) => engine.request(path, { method: "POST", body });
  const stepOn = ({ pathname, targets }: Page) => {
    const { step, notice, finished, speed } = engine.getSnapshot();
    return nextStep(
      { objective: script.objectives[step], notice: notice !== null, finished, speed, pathname },
      (target) => targets[target] ?? null,
    );
  };
  /** O alvo aceso na tela, que precisa estar entre os controles dela. */
  const targetOn = (current: Page) => {
    const found = stepOn(current);
    expect(found && current.targets[found.target]).toBeTruthy();
    return found?.target;
  };
  const buyStock = () =>
    post(`/api/variable-income/${ticker}/orders`, { type: "market", action: "buy", quantity: 10, leveraged: false });
  const invest = () => post(`/api/fixed-income/${cdbUuid}/buy`, { quantity: "5000" });
  const play = () => post("/api/set-speed", { speed: 1 });
  const turnMonth = () => {
    play();
    vi.advanceTimersByTime(60_000);
  };
  const openReturns = () =>
    engine.request(`/api/statistics/returns?simulation_ids=${recording.simulationId}`, {
      method: "GET",
      body: undefined,
    });
  return { post, stepOn, targetOn, buyStock, invest, play, turnMonth, openReturns };
}

describe("destaque do próximo passo", () => {
  beforeEach(() => vi.useFakeTimers());
  afterEach(() => vi.useRealTimers());

  it("leva à compra, um controle por vez", () => {
    const { targetOn } = setup();
    expect(targetOn(home)).toBe("menu:variable-income");
    expect(targetOn(stockList)).toBe(`row:${ticker}`);
    expect(targetOn(page("/variable-income", { "clear-filters": button }))).toBe("clear-filters");
    expect(targetOn(page("/variable-income/OUTRA3"))).toBe("menu:variable-income");

    expect(targetOn(stockTicket())).toBe("order-size");
    expect(targetOn(stockTicket({ "order-size": field("9") }))).toBe("order-size");
    expect(targetOn(stockTicket({ "order-size": field("100") }))).toBe("order-size");
    expect(targetOn(stockTicket({ "order-size": field("10") }))).toBe("order-submit");
  });

  it("volta a boleta à compra a mercado em quantidade", () => {
    const { targetOn } = setup();
    expect(targetOn(stockTicket({ "order-buy": button }))).toBe("order-buy");
    expect(targetOn(stockTicket({ "order-market": button }))).toBe("order-market");
    expect(targetOn(stockTicket({ "order-trigger": marked }))).toBe("order-trigger");
    expect(targetOn(stockTicket({ "order-quantity-mode": button }))).toBe("order-quantity-mode");
    expect(targetOn(stockTicket({ "order-exit": marked }))).toBe("order-exit");
  });

  it("desliga a margem antes de mandar confirmar a compra", () => {
    const { stepOn } = setup();
    const ready = { "order-size": field("10") };
    expect(stepOn(stockTicket({ ...ready, "order-margin": marked }))).toEqual({
      target: "order-margin",
      balloon: "Desligue a compra com margem.",
      veil: false,
    });
    expect(stepOn(stockTicket(ready))?.target).toBe("order-submit");
  });

  it("no cartão verde, o alvo é o play em todo objetivo", () => {
    const { stepOn, buyStock, invest, turnMonth } = setup();
    const resume = { target: "play", balloon: "Aperte o play para seguir.", veil: false };
    buyStock();
    expect(stepOn(stockTicket())).toEqual(resume);
    invest();
    expect(stepOn(cdbTicket("R$ 5.000,00"))).toEqual(resume);
    turnMonth();
    expect(stepOn(home)).toEqual(resume);
  });

  it("da compra feita à aplicação", () => {
    const { targetOn, stepOn, buyStock, play } = setup();
    buyStock();
    play();
    expect(targetOn(stockTicket())).toBe("menu:fixed-income");
    expect(targetOn(offerList)).toBe(`row:${cdbUuid}`);
    expect(targetOn(page("/fixed-income", { "offer-filters": button }))).toBe("offer-filters");
    expect(targetOn(page(`/fixed-income/${cdbUuid}`, { "invest-tab": button }))).toBe("invest-tab");
    expect(targetOn(cdbTicket("R$ 0,00"))).toBe("invest-amount");
    expect(targetOn(cdbTicket("R$ 50,00"))).toBe("invest-amount");
    expect(targetOn(cdbTicket("R$ 5.000,00"))).toBe("invest-submit");
    expect(stepOn(cdbTicket("R$ 0,00"))?.balloon).toBe(`Digite ${displayMoney(5000)} no valor.`);
  });

  it("sugere a velocidade enquanto o mês passa", () => {
    const { targetOn, stepOn, buyStock, invest, play, post } = setup();
    buyStock();
    invest();
    play();
    expect(targetOn(home)).toBe("speed");
    post("/api/set-speed", { speed: 0 });
    expect(stepOn(home)?.balloon).toBe("Aperte o play: os pregões passam até virar o mês.");
  });

  it("do mês virado ao Encerrar", () => {
    const { targetOn, buyStock, invest, turnMonth, play, openReturns } = setup();
    buyStock();
    invest();
    turnMonth();
    play();
    expect(targetOn(home)).toBe("menu:statistics");
    expect(targetOn(statistics("overview"))).toBe("tab:returns");
    expect(targetOn(statistics("returns"))).toBe("tab:overview");

    openReturns();
    expect(targetOn(page("/statistics", { "end-guided": button }))).toBe("end-guided");
    // Com o painel recolhido
    expect(targetOn(page("/statistics", { "open-guide": button }))).toBe("open-guide");
    play();
    expect(targetOn(page("/statistics", { "end-guided": button }))).toBe("end-guided");
  });

  it("com uma janela aberta sem o alvo do passo, o alvo é fechá-la", () => {
    const { targetOn } = setup();
    const dialog: Page = { pathname: `/variable-income/${ticker}`, targets: { [CLOSE_DIALOG]: button } };
    expect(targetOn(dialog)).toBe(CLOSE_DIALOG);
  });
});
