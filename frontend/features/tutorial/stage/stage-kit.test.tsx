import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, describe, expect, it, vi } from "vitest";
import { StageContext } from "./stage-context";
import { measureOnce, measureRect } from "./measure";
import { Guide, StageHighlight } from "./stage-kit";

const absent = () => null;
const root = { current: null };

const inStage = (node: React.ReactNode) =>
  renderToStaticMarkup(<StageContext.Provider value={{ root }}>{node}</StageContext.Provider>);

describe("measureRect", () => {
  it("devolve nulo quando o alvo não está em cena", () => {
    expect(measureRect({} as HTMLElement, absent)).toBeNull();
  });

  it("mede o alvo a partir do canto da raiz", () => {
    const box = (left: number, top: number, width: number, height: number) =>
      ({ getBoundingClientRect: () => ({ left, top, width, height }) }) as HTMLElement;
    const rect = measureRect(box(100, 50, 400, 300), () => box(130, 90, 80, 20));

    expect(rect).toEqual({ x: 30, y: 40, width: 80, height: 20 });
  });
});

describe("alvo mais largo que a peça", () => {
  it("é medido só no trecho que a peça mostra", () => {
    const box = (left: number, top: number, width: number, height: number) =>
      ({ getBoundingClientRect: () => ({ left, top, width, height }) }) as HTMLElement;

    expect(measureRect(box(0, 0, 400, 300), () => box(20, 10, 500, 40))).toEqual({
      x: 20,
      y: 10,
      width: 380,
      height: 40,
    });
  });
});

describe("alvo ausente", () => {
  it("o holofote não quebra e não desenha nada", () => {
    expect(inStage(<StageHighlight variant="spotlight" finder={absent} id="missing" />)).toBe("");
  });

  it("o guia sem alvo da cena não desenha nada", () => {
    expect(inStage(<Guide target={undefined} beat={0} />)).toBe("");
  });

  it("o guia com alvo ausente mantém o cursor e dispensa o holofote", () => {
    const html = inStage(<Guide target={{ id: "missing", finder: absent }} beat={0} />);

    expect(html).toContain("<svg");
  });
});

describe("medida única do alvo", () => {
  afterEach(() => vi.useRealTimers());

  it("lê uma vez, só depois da espera, e entrega a medida", () => {
    vi.useFakeTimers();
    const read = vi.fn(() => ({ x: 10, y: 20, width: 30, height: 40 }));
    const publish = vi.fn();

    measureOnce(read, publish, 750);
    vi.advanceTimersByTime(749);
    expect(read).not.toHaveBeenCalled();

    vi.advanceTimersByTime(1);
    vi.advanceTimersByTime(5000);
    expect(read).toHaveBeenCalledTimes(1);
    expect(publish).toHaveBeenCalledExactlyOnceWith({ x: 10, y: 20, width: 30, height: 40 });
  });

  it("sem alvo em cena não entrega nada nem tenta de novo", () => {
    vi.useFakeTimers();
    const read = vi.fn(() => null);
    const publish = vi.fn();

    measureOnce(read, publish, 750);
    vi.advanceTimersByTime(5000);

    expect(read).toHaveBeenCalledTimes(1);
    expect(publish).not.toHaveBeenCalled();
  });

  it("cancelada, não lê", () => {
    vi.useFakeTimers();
    const read = vi.fn(() => null);

    measureOnce(read, vi.fn(), 750)();
    vi.advanceTimersByTime(5000);

    expect(read).not.toHaveBeenCalled();
  });
});
