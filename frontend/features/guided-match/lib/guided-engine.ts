import type { GuidedAnswer, GuidedTransport } from "@/shared/lib/guided-transport";
import type { OrderPreviewRequest } from "@/types";
import { previewOf } from "./order-preview";
import { recordedResponse } from "./recorded";
import type { GuidedObjective, GuidedScript, RecordedRoute } from "./script-types";

/** Avisos do servidor real que seguem chegando durante o tutorial: o tutorial acaba quando a sala começa uma partida. */
const ROOM_EVENTS: readonly string[] = [
  "simulation_started",
  "simulation_ended",
  "simulation_selected",
  "simulation_deleted",
];

/** Intervalo entre dois pregões na velocidade 1; velocidades maiores dividem este valor. */
const DAY_MS = 900;
const MIN_DAY_MS = 120;

export type GuidedSnapshot = {
  /** Quadro em cena: o pregão que as telas mostram. */
  cursor: number;
  date: string;
  speed: number;
  /** Índice do objetivo em curso; igual ao total quando todos foram cumpridos. */
  step: number;
  /** Objetivo recém-cumprido cujo cartão ainda está aberto: some quando o jogador aperta o play. */
  notice: { objectiveId: string; text: string } | null;
  /** O tempo parou porque um objetivo foi cumprido. */
  pausedByObjective: boolean;
  /** Recusa mais recente do roteiro, mostrada no painel. */
  blocked: string | null;
  finished: boolean;
};

type Listener = () => void;

const ok = (body: unknown): GuidedAnswer => ({ status: 200, body });
const refusal = (message: string): GuidedAnswer => ({ status: 409, body: { message } });
const missing = (): GuidedAnswer => ({ status: 404, body: { message: "Esta tela fica fora deste tutorial." } });

const isEmpty = (value: unknown) => value === undefined || value === null || value === false || value === "";

/**
 * A partida gravada rodando no navegador: responde às chamadas da API com o quadro em cena e anda
 * pelos quadros quando o jogador aperta o play. O servidor não participa.
 */
export class GuidedEngine implements GuidedTransport {
  private snapshot: GuidedSnapshot;
  private readonly listeners = new Set<Listener>();
  private ticker: ReturnType<typeof setInterval> | null = null;

  private readonly script: GuidedScript;
  /** Chamado quando o servidor avisa que a sala começou uma partida: o tutorial acaba na hora. */
  private readonly onRoomMatch: () => void;
  /** Chamado quando o último objetivo fecha. */
  private readonly onFinished: () => void;

  constructor(script: GuidedScript, onRoomMatch: () => void, onFinished: () => void = () => {}) {
    this.script = script;
    this.onRoomMatch = onRoomMatch;
    this.onFinished = onFinished;
    this.snapshot = {
      cursor: 0,
      date: this.frameDate(0),
      speed: 0,
      step: 0,
      notice: null,
      pausedByObjective: false,
      blocked: null,
      finished: false,
    };
  }

  // ----- Estado observável -----

  subscribe = (listener: Listener) => {
    this.listeners.add(listener);
    return () => void this.listeners.delete(listener);
  };

  getSnapshot = () => this.snapshot;

  private update(patch: Partial<GuidedSnapshot>) {
    this.snapshot = { ...this.snapshot, ...patch };
    this.listeners.forEach((listener) => listener());
  }

  private frameDate(cursor: number) {
    return this.script.frames[cursor]?.date ?? "";
  }

  private get objective(): GuidedObjective | undefined {
    return this.script.objectives[this.snapshot.step];
  }

  /** Para o relógio do tutorial; chamado ao encerrar. */
  dispose() {
    this.stopTicker();
    this.listeners.clear();
  }

  // ----- Transporte -----

  acceptsRealtime(event: string) {
    if (!ROOM_EVENTS.includes(event)) return false;
    if (event === "simulation_started") this.onRoomMatch();
    return true;
  }

  request(path: string, init: { method: string; body: unknown }): GuidedAnswer {
    const url = new URL(path, "http://guided.local");
    const method = init.method.toLowerCase();
    const body = (init.body ?? {}) as Record<string, unknown>;

    if (method === "post") return this.post(url.pathname, body);
    if (method !== "get") return missing();
    return this.get(url);
  }

  private get(url: URL): GuidedAnswer {
    const { pathname } = url;
    this.visit(pathname);

    if (pathname === "/api/get-simulation-state") return this.simulationState();

    const projection = /^\/api\/fixed-income\/([^/]+)\/projection$/.exec(pathname);
    if (projection) return this.projection(projection[1] ?? "", url);

    // Só o título do roteiro abre; os demais respondem com o motivo
    const asset = /^\/api\/fixed-income\/([^/]+)$/.exec(pathname);
    const invest = this.investTrigger();
    if (asset && invest && invest.assetUuid !== asset[1]) return refusal(invest.refusal);

    const route = this.lookup("get", url.pathname + url.search) ?? this.lookupByPath("get", pathname);
    return route ? ok(route.response) : missing();
  }

  private post(pathname: string, body: Record<string, unknown>): GuidedAnswer {
    if (pathname === "/api/set-speed") return this.setSpeed(Number(body.speed));

    const preview = /^\/api\/variable-income\/([^/]+)\/order-preview$/.exec(pathname);
    if (preview) return this.orderPreview(preview[1] ?? "", body);

    const order = /^\/api\/variable-income\/([^/]+)\/orders$/.exec(pathname);
    if (order) return this.submitOrder(order[1] ?? "", body);

    const buy = /^\/api\/fixed-income\/([^/]+)\/buy$/.exec(pathname);
    if (buy) return this.buyFixedIncome(buy[1] ?? "", body);

    const indicators = this.lookupByPath("post", pathname);
    return indicators ? ok(indicators.response) : missing();
  }

  // ----- Leituras -----

  private simulationState(): GuidedAnswer {
    const recorded = this.lookup("get", "/api/get-simulation-state");
    if (!recorded) return missing();
    const { speed } = this.snapshot;
    return ok({ ...(recorded.response as Record<string, unknown>), speed, pause_reason: speed > 0 ? null : "HOST" });
  }

  /** A projeção do valor do roteiro é a gravada; qualquer outro valor mostra a projeção de R$ 0, e a recusa vem ao aplicar. */
  private projection(uuid: string, url: URL): GuidedAnswer {
    const invest = this.investTrigger();
    if (invest && invest.assetUuid !== uuid) return refusal(invest.refusal);
    const amount = Number(url.searchParams.get("amount") ?? 0);
    const wanted = invest && amount === invest.amount ? amount : 0;
    const base = `/api/fixed-income/${uuid}/projection?amount=`;
    const route = this.lookup("get", `${base}${wanted}`) ?? this.lookupByPath("get", url.pathname);
    return route ? ok(route.response) : missing();
  }

  private investTrigger() {
    for (const { trigger } of this.script.objectives) {
      if (trigger.kind === "invest") return trigger;
    }
    return undefined;
  }

  /** A última gravação da rota que o quadro em cena já enxerga. */
  private lookup(method: RecordedRoute["method"], url: string): RecordedRoute | undefined {
    for (let index = this.snapshot.cursor; index >= 0; index -= 1) {
      const found = this.script.frames[index]?.routes.find((route) => route.method === method && route.url === url);
      if (found) return found;
    }
    return undefined;
  }

  /** Mesma rota ignorando a query, para pedidos que a gravação não viu com os mesmos parâmetros. */
  private lookupByPath(method: RecordedRoute["method"], pathname: string): RecordedRoute | undefined {
    for (let index = this.snapshot.cursor; index >= 0; index -= 1) {
      const found = this.script.frames[index]?.routes.find(
        (route) => route.method === method && route.url.split("?")[0] === pathname,
      );
      if (found) return found;
    }
    return undefined;
  }

  // ----- Ações do jogador -----

  /** A prévia acompanha qualquer ordem que o jogador digite; a recusa da que foge do roteiro vem ao enviar. */
  private orderPreview(ticker: string, body: Record<string, unknown>): GuidedAnswer {
    const recorded = recordedResponse(
      this.script.frames,
      this.snapshot.cursor,
      "/api/variable-income/{asset}/order-preview",
      `/api/variable-income/${ticker}/order-preview`,
    );
    return recorded ? ok(previewOf(recorded, body as OrderPreviewRequest)) : missing();
  }

  private submitOrder(ticker: string, body: Record<string, unknown>): GuidedAnswer {
    const objective = this.objective;
    if (!objective || objective.trigger.kind !== "order") {
      return refusal(objective ? `Agora o tutorial pede: ${objective.title.toLowerCase()}.` : "Os objetivos acabaram.");
    }
    const trigger = objective.trigger;
    if (ticker !== trigger.ticker || body.type !== "market" || !this.fitsOrder(trigger, body)) {
      return refusal(trigger.refusal);
    }
    const route = this.script.frames[trigger.frame]?.routes.find(
      (candidate) => candidate.method === "post" && candidate.url === `/api/variable-income/${ticker}/orders`,
    );
    this.reach(trigger.frame);
    this.complete(objective);
    return ok(route?.response ?? {});
  }

  /** O motivo de a aplicação não caber no objetivo em curso; nulo quando é a do roteiro. */
  private investRefusal(uuid: string, body: Record<string, unknown>) {
    const objective = this.objective;
    if (!objective || objective.trigger.kind !== "invest") {
      return objective ? `Agora o tutorial pede: ${objective.title.toLowerCase()}.` : "Os objetivos acabaram.";
    }
    const { trigger } = objective;
    return uuid === trigger.assetUuid && Number(body.quantity) === trigger.amount ? null : trigger.refusal;
  }

  check(path: string, init: { method: string; body: unknown }) {
    const buy = /^\/api\/fixed-income\/([^/?]+)\/buy$/.exec(path);
    if (!buy || init.method.toLowerCase() !== "post") return null;
    return this.investRefusal(buy[1] ?? "", (init.body ?? {}) as Record<string, unknown>);
  }

  private buyFixedIncome(uuid: string, body: Record<string, unknown>): GuidedAnswer {
    const reason = this.investRefusal(uuid, body);
    if (reason !== null) return refusal(reason);
    const objective = this.objective;
    if (!objective || objective.trigger.kind !== "invest") return refusal("Os objetivos acabaram.");
    const { trigger } = objective;
    this.reach(trigger.frame);
    this.complete(objective);
    return { status: 204, body: undefined };
  }

  /** A boleta aceita só a compra a mercado da quantidade do roteiro, sem valor, máximo, limite nem alavancagem. */
  private fitsOrder(trigger: { quantity: number }, body: Record<string, unknown>) {
    return (
      body.action === "buy" &&
      Number(body.quantity) === trigger.quantity &&
      isEmpty(body.amount) &&
      isEmpty(body.max_size) &&
      isEmpty(body.limit_price) &&
      isEmpty(body.leveraged)
    );
  }

  private setSpeed(speed: number): GuidedAnswer {
    if (!(speed > 0)) {
      this.stopTicker();
      this.update({ speed: 0 });
      return ok({ speed: 0 });
    }
    const limit = this.playLimit();
    if (this.snapshot.cursor >= limit) {
      this.stopTicker();
      // O play fecha o cartão verde também quando o tempo espera o objetivo; no fim, o cartão fica com o Encerrar
      const objective = this.objective;
      this.update({
        speed: 0,
        blocked: objective?.holdTime ?? "Os objetivos acabaram: encerre quando quiser.",
        ...(objective && { notice: null, pausedByObjective: false }),
      });
      return ok({ speed: 0 });
    }
    this.update({ speed, notice: null, pausedByObjective: false, blocked: null });
    this.startTicker(speed);
    return ok({ speed });
  }

  /** Último quadro a que o tempo pode chegar com o objetivo em curso. */
  private playLimit() {
    const objective = this.objective;
    if (!objective) return this.snapshot.cursor;
    const { trigger } = objective;
    if (trigger.kind === "order" || trigger.kind === "invest") return trigger.frame - 1;
    if (trigger.kind === "time") return trigger.frame;
    return this.snapshot.cursor;
  }

  // ----- Relógio -----

  private startTicker(speed: number) {
    this.stopTicker();
    this.ticker = setInterval(() => this.tick(), Math.max(DAY_MS / speed, MIN_DAY_MS));
  }

  private stopTicker() {
    if (this.ticker !== null) clearInterval(this.ticker);
    this.ticker = null;
  }

  private tick() {
    const next = this.snapshot.cursor + 1;
    this.reach(next);
    const objective = this.objective;
    if (objective?.trigger.kind === "time" && next >= objective.trigger.frame) {
      this.complete(objective);
      return;
    }
    if (next >= this.playLimit()) {
      this.stopTicker();
      this.update({ speed: 0 });
    }
  }

  private reach(cursor: number) {
    const last = this.script.frames.length - 1;
    const bounded = Math.min(cursor, last);
    this.update({ cursor: bounded, date: this.frameDate(bounded), blocked: null });
  }

  // ----- Objetivos -----

  /** Abrir a tela de um objetivo de leitura o cumpre. */
  private visit(pathname: string) {
    const objective = this.objective;
    if (objective?.trigger.kind !== "visit" || !pathname.startsWith(objective.trigger.path)) return;
    this.complete(objective);
  }

  /** O objetivo cumprido pausa o tempo e abre o cartão do que aconteceu. */
  private complete(objective: GuidedObjective) {
    this.stopTicker();
    const step = this.snapshot.step + 1;
    const finished = step >= this.script.objectives.length;
    this.update({
      step,
      speed: 0,
      pausedByObjective: true,
      notice: { objectiveId: objective.id, text: objective.completed() },
      blocked: null,
      finished,
    });
    if (finished) this.onFinished();
  }
}
