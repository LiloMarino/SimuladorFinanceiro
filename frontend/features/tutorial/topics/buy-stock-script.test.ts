import { describe, expect, it } from "vitest";
import { topicList } from "../lib/topics";
import {
  BOUGHT,
  CONFIRM,
  DETAIL,
  LIST,
  PORTFOLIO,
  ROW,
  SIZE,
  SIZE_FINDER,
  SUMMARY,
  TARGETS,
  TICKET,
} from "./buy-stock-script";

const topic = topicList.find((item) => item.id === "buy-stock");
const stepOf = (beat: number) => topic?.beats[beat]?.step;

describe("passo a passo de comprar uma ação", () => {
  it("cada trecho da animação pertence ao passo do texto que ele mostra", () => {
    expect([LIST, ROW, DETAIL].map(stepOf)).toEqual([0, 0, 0]);
    expect([TICKET, SIZE].map(stepOf)).toEqual([1, 1]);
    expect(stepOf(SUMMARY)).toBe(2);
    expect([CONFIRM, BOUGHT, PORTFOLIO].map(stepOf)).toEqual([3, 3, 3]);
  });

  it("o passo 2 clica no campo de quantidade, onde a digitação acontece", () => {
    const field = { id: "order-size", getAttribute: () => null } as unknown as HTMLElement;
    const root = { querySelector: (selector: string) => (selector === "#order-size" ? field : null) } as HTMLElement & {
      querySelector: (selector: string) => HTMLElement | null;
    };

    expect(TARGETS[SIZE]?.finder(root)).toBe(field);
    expect(SIZE_FINDER(root)).toBe(field);
    expect(TARGETS[SIZE]?.click).toBe(true);
  });

  it("o passo 3 leva o cursor ao resumo da boleta e o destaca", () => {
    const target = TARGETS[SUMMARY];

    expect(target?.cursor).not.toBe(false);
    expect(target?.spotlight).not.toBe(false);
    expect(target?.click).toBeFalsy();
  });

  it("o passo 4 confirma e destaca a posição na carteira", () => {
    expect(TARGETS[CONFIRM]?.click).toBe(true);
    expect(TARGETS[PORTFOLIO]?.cursor).toBe(false);
    expect(TARGETS[PORTFOLIO]?.spotlight).not.toBe(false);
  });

  it("todo trecho da linha do tempo tem alvo", () => {
    topic?.beats.forEach((_, beat) => expect(TARGETS[beat]).toBeDefined());
  });
});
