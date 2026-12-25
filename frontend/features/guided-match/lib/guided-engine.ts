import type { GuidedAnswer, GuidedCall, GuidedTransport } from "@/shared/lib/guided-transport";
import { ok, refusal } from "./answers";
import { recordedResponse } from "./recorded";
import type { GuidedObjective, GuidedScript, GuidedTrigger, RecordedRoute, SendMethod } from "./script-types";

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
const STATE_PATH = "/api/get-simulation-state";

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

type RequestTrigger = Extract<GuidedTrigger, { kind: "request" }>;
type Method = "get" | SendMethod;
type Body = Record<string, unknown>;

const missing = (): GuidedAnswer => ({ status: 404, body: { message: "Esta tela fica fora deste tutorial." } });

const isEmpty = (value: unknown) => value === undefined || value === null || value === false || value === "";

const isNumeric = (value: unknown) =>
  (typeof value === "number" || typeof value === "string") && value !== "" && Number.isFinite(Number(value));

const isRecord = (value: unknown): value is Body =>
  typeof value === "object" && value !== null && !Array.isArray(value);

/** O pedido bate com o esperado: número e texto do mesmo número valem igual, e campo fora do esperado vai vazio. */
function fits(expected: unknown, actual: unknown): boolean {
  if (isEmpty(expected)) return isEmpty(actual);
  if (typeof expected === "number" || typeof actual === "number") {
    return isNumeric(expected) && isNumeric(actual) && Number(expected) === Number(actual);
  }
  if (Array.isArray(expected)) return Array.isArray(actual) && sameItems(expected, actual);
  if (isRecord(expected)) {
    return (
      isRecord(actual) &&
      Object.keys({ ...expected, ...actual }).every((key) =>
        key in expected ? fits(expected[key], actual[key]) : isEmpty(actual[key]),
      )
    );
  }
  return expected === actual;
}

/** A lista vale como conjunto: cada item esperado bate com um item do pedido, na ordem em que o jogador marcou. */
function sameItems(expected: unknown[], actual: unknown[]) {
  const left = [...actual];
  return (
    actual.length === expected.length &&
    expected.every((item) => {
      const found = left.findIndex((candidate) => fits(item, candidate));
      if (found >= 0) left.splice(found, 1);
      return found >= 0;
    })
  );
}

/** Os valores dos trechos `{...}` quando o caminho é o desta rota; nulo quando é de outra. */
function matchRoute(template: string, pathname: string) {
  const expected = template.split("/");
  const actual = pathname.split("/");
  if (expected.length !== actual.length) return null;
  const params: Record<string, string> = {};
  for (const [index, part] of expected.entries()) {
    const value = actual[index] ?? "";
    if (part.startsWith("{")) params[part.slice(1, -1)] = value;
    else if (part !== value) return null;
  }
  return params;
}

const parse = (path: string) => new URL(path, "http://guided.local");

/**
 * A partida gravada rodando no navegador: responde às chamadas da API com o quadro em cena e anda
 * pelos quadros quando o jogador aperta o play. O servidor não participa.
 */
export class GuidedEngine implements GuidedTransport {
  private snapshot: GuidedSnapshot;
  private readonly listeners = new Set<Listener>();
  private timer: ReturnType<typeof setTimeout> | null = null;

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
    this.stopClock();
    this.listeners.clear();
  }

  // ----- Transporte -----

  acceptsRealtime(event: string) {
    if (!ROOM_EVENTS.includes(event)) return false;
    if (event === "simulation_started") this.onRoomMatch();
    return true;
  }

  request(path: string, call: GuidedCall): GuidedAnswer {
    const url = parse(path);
    const method = call.method.toLowerCase() as Method;
    const body = (call.body ?? {}) as Body;
    return method === "get" ? this.get(url, call.account) : this.send(method, url, body, call.account);
  }

  check(path: string, call: GuidedCall) {
    const method = call.method.toLowerCase() as Method;
    if (method === "get") return null;
    const verdict = this.judge(method, parse(path), (call.body ?? {}) as Body, call.account);
    return typeof verdict === "string" ? verdict : null;
  }

  private get(url: URL, account: number | undefined): GuidedAnswer {
    this.visit(url.pathname);
    if (url.pathname === STATE_PATH) return this.simulationState();
    return this.declared("get", url, {}, account) ?? this.recorded("get", url, account) ?? missing();
  }

  private send(method: SendMethod, url: URL, body: Body, account: number | undefined): GuidedAnswer {
    if (url.pathname === "/api/set-speed") return this.setSpeed(Number(body.speed));
    const verdict = this.judge(method, url, body, account);
    if (typeof verdict === "string") return refusal(verdict);
    if (verdict) return this.perform(verdict.objective, verdict.trigger);
    return this.declared(method, url, body, account) ?? this.recorded(method, url, account) ?? missing();
  }

  // ----- Leituras -----

  private simulationState(): GuidedAnswer {
    const recorded = recordedResponse(this.script.frames, this.snapshot.cursor, STATE_PATH, STATE_PATH);
    if (!recorded) return missing();
    const { speed } = this.snapshot;
    // A pausa que a própria partida fez vem do quadro; as demais são do host
    const reason = recorded.pause_reason ?? "HOST";
    return ok({ ...recorded, speed, pause_reason: speed > 0 ? null : reason });
  }

  /** A resposta que o roteiro calcula para esta rota. */
  private declared(method: Method, url: URL, body: Body, account: number | undefined): GuidedAnswer | null {
    for (const route of this.script.answers) {
      const params = route.method === method ? matchRoute(route.path, url.pathname) : null;
      if (params) return route.answer({ url, params, body, account, cursor: this.snapshot.cursor });
    }
    return null;
  }

  /**
   * A última gravação da rota que o quadro em cena já enxerga, na conta do pedido; um pedido com
   * parâmetros que a gravação não viu responde com a mesma rota, ignorando a query.
   */
  private recorded(method: Method, url: URL, account: number | undefined): GuidedAnswer | null {
    const exact = url.pathname + url.search;
    const sameCall = (route: RecordedRoute) => route.method === method && route.account === account;
    const found =
      this.lookup((route) => sameCall(route) && route.url === exact) ??
      this.lookup((route) => sameCall(route) && route.url.split("?")[0] === url.pathname);
    return found ? ok(found.response) : null;
  }

  private lookup(wanted: (route: RecordedRoute) => boolean): RecordedRoute | undefined {
    for (let index = this.snapshot.cursor; index >= 0; index -= 1) {
      const found = this.script.frames[index]?.routes.find(wanted);
      if (found) return found;
    }
    return undefined;
  }

  // ----- Ações do jogador -----

  /** A resposta gravada do gesto, no quadro dele. */
  private gestureRecord(trigger: RequestTrigger) {
    return this.script.frames[trigger.frame]?.routes.find(
      (route) => route.method === trigger.method && route.url === trigger.url && route.account === trigger.account,
    );
  }

  private sharesRoute(trigger: GuidedTrigger, method: Method, url: URL) {
    if (trigger.kind !== "request" || trigger.method !== method) return false;
    const record = this.gestureRecord(trigger);
    return record !== undefined && matchRoute(record.path, url.pathname) !== null;
  }

  /**
   * O que o envio é para o roteiro: o gesto do objetivo em curso, o motivo da recusa numa rota de gesto, ou
   * nulo numa rota sem gesto.
   */
  private judge(method: SendMethod, url: URL, body: Body, account: number | undefined) {
    if (!this.script.objectives.some(({ trigger }) => this.sharesRoute(trigger, method, url))) return null;
    const objective = this.objective;
    if (!objective) return "Os objetivos acabaram.";
    const { trigger } = objective;
    if (trigger.kind !== "request" || !this.sharesRoute(trigger, method, url)) {
      return `Agora o tutorial pede: ${objective.title.toLowerCase()}.`;
    }
    return url.pathname + url.search === trigger.url && account === trigger.account && fits(trigger.body, body)
      ? { objective, trigger }
      : trigger.refusal;
  }

  private perform(objective: GuidedObjective, trigger: RequestTrigger): GuidedAnswer {
    const record = this.gestureRecord(trigger);
    this.reach(trigger.frame);
    this.complete(objective);
    return { status: (record && "status" in record && record.status) || 200, body: record?.response };
  }

  private setSpeed(speed: number): GuidedAnswer {
    if (!(speed > 0)) {
      this.stopClock();
      this.update({ speed: 0 });
      return ok({ speed: 0 });
    }
    const limit = this.playLimit();
    if (this.snapshot.cursor >= limit) {
      this.stopClock();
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
    this.startClock();
    return ok({ speed });
  }

  /** Último quadro a que o tempo pode chegar com o objetivo em curso. */
  private playLimit() {
    const objective = this.objective;
    if (!objective) return this.snapshot.cursor;
    const { trigger } = objective;
    if (trigger.kind === "request") return trigger.frame - 1;
    if (trigger.kind === "time") return trigger.frame;
    return this.snapshot.cursor;
  }

  // ----- Relógio -----

  private startClock() {
    this.stopClock();
    const passage = this.script.frames[this.snapshot.cursor + 1]?.passage;
    const delay = passage ? MIN_DAY_MS : Math.max(DAY_MS / this.snapshot.speed, MIN_DAY_MS);
    this.timer = setTimeout(() => this.tick(), delay);
  }

  private stopClock() {
    if (this.timer !== null) clearTimeout(this.timer);
    this.timer = null;
  }

  private tick() {
    const next = this.snapshot.cursor + 1;
    this.reach(next);
    const objective = this.objective;
    if (objective?.trigger.kind === "time" && next >= objective.trigger.frame) {
      this.complete(objective);
      return;
    }
    if (next >= this.playLimit() || this.pausesMatch(next)) {
      this.stopClock();
      this.update({ speed: 0 });
      return;
    }
    this.startClock();
  }

  /** O quadro em que a própria partida pausou. */
  private pausesMatch(cursor: number) {
    const state = this.script.frames[cursor]?.routes.find((route) => route.path === STATE_PATH);
    const reason = state?.response && "pause_reason" in state.response ? state.response.pause_reason : null;
    return reason !== null && reason !== "HOST";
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
    this.stopClock();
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
