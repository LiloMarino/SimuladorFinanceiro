import { afterEach, describe, expect, it, vi } from "vitest";
import { guidedTransport } from "@/shared/lib/guided-transport";
import { recording } from "../scripts/first-match.frames";
import { guidedTutorials } from "../scripts";
import { endGuided, startGuided } from "./guided-session";

const meta = guidedTutorials[0]!;
const { ticker, cdbUuid } = recording;

const store = new Map<string, string>();
vi.stubGlobal("localStorage", {
  getItem: (key: string) => store.get(key) ?? null,
  setItem: (key: string, value: string) => void store.set(key, value),
});

describe("sessão guiada", () => {
  afterEach(() => {
    endGuided();
    store.clear();
    vi.useRealTimers();
  });

  it("liga o transporte ao começar e o desliga ao encerrar", async () => {
    expect(guidedTransport()).toBeNull();
    await startGuided(meta);
    expect(guidedTransport()).not.toBeNull();
    endGuided();
    expect(guidedTransport()).toBeNull();
  });

  it("o aviso de partida iniciada na sala encerra o tutorial e o progresso se perde", async () => {
    await startGuided(meta);
    guidedTransport()?.acceptsRealtime("simulation_started");
    expect(guidedTransport()).toBeNull();
    expect(store.size).toBe(0);
  });

  it("concluir os quatro objetivos marca o tutorial como feito", async () => {
    vi.useFakeTimers();
    await startGuided(meta);
    const transport = guidedTransport();
    const call = (path: string, method: string, body: unknown) => transport?.request(path, { method, body });
    call(`/api/variable-income/${ticker}/orders`, "POST", {
      type: "market",
      action: "buy",
      quantity: 10,
      leveraged: false,
    });
    call(`/api/fixed-income/${cdbUuid}/buy`, "POST", { quantity: "5000" });
    call("/api/set-speed", "POST", { speed: 1 });
    vi.advanceTimersByTime(60_000);
    call(`/api/statistics/returns?simulation_ids=${recording.simulationId}`, "GET", undefined);
    expect(store.get("guided-tutorials-done")).toBe(meta.id);
  });
});
