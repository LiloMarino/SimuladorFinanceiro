import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { StageContext } from "./stage-context";
import { measureRect } from "./measure";
import { Guide, Highlight } from "./stage-kit";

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
    expect(inStage(<Highlight variant="spotlight" finder={absent} id="missing" />)).toBe("");
  });

  it("o guia sem alvo da cena não desenha nada", () => {
    expect(inStage(<Guide target={undefined} beat={0} />)).toBe("");
  });

  it("o guia com alvo ausente mantém o cursor e dispensa o holofote", () => {
    const html = inStage(<Guide target={{ id: "missing", finder: absent }} beat={0} />);

    expect(html).toContain("<svg");
  });
});
