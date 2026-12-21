import { describe, expect, it } from "vitest";
import { topicList } from "../lib/topics";
import {
  ALERT,
  AMOUNT,
  BACK_TERM,
  COST,
  LONG_MARK_FINDER,
  OFFER,
  RATE,
  REVIEW,
  REVIEW_BUTTON,
  SHORT_MARK_FINDER,
  SHORT_TERM,
  SIGNED,
  TARGETS,
} from "./take-loan-script";

const topic = topicList.find((item) => item.id === "take-loan");
const stepOf = (beat: number) => topic?.beats[beat]?.step;

// Raiz de mentira com os rótulos das marcas do prazo
const marks = ["6", "12", "24", "36", "48", "60", "12 meses"];
const root = {
  querySelectorAll: () => marks.map((textContent) => ({ textContent })),
} as unknown as HTMLElement;

describe("passo a passo de pegar crédito", () => {
  it("cada trecho da animação pertence ao passo do texto que ele mostra", () => {
    expect([OFFER, RATE].map(stepOf)).toEqual([0, 0]);
    expect(stepOf(AMOUNT)).toBe(1);
    expect([COST, SHORT_TERM, BACK_TERM].map(stepOf)).toEqual([2, 2, 2]);
    expect(stepOf(ALERT)).toBe(3);
    expect([REVIEW_BUTTON, REVIEW, SIGNED].map(stepOf)).toEqual([4, 4, 4]);
  });

  it("o cursor clica nas marcas de 12 e de 24 meses, e não no texto do prazo", () => {
    expect((SHORT_MARK_FINDER(root) as unknown as { textContent: string }).textContent).toBe("12");
    expect((LONG_MARK_FINDER(root) as unknown as { textContent: string }).textContent).toBe("24");
    expect(TARGETS[SHORT_TERM]?.click).toBe(true);
    expect(TARGETS[BACK_TERM]?.click).toBe(true);
  });

  it("clica no campo de valor e em Revisar e assinar; a revisão aparece sem cursor", () => {
    expect(TARGETS[AMOUNT]?.click).toBe(true);
    expect(TARGETS[REVIEW_BUTTON]?.click).toBe(true);
    expect(TARGETS[REVIEW]?.cursor).toBe(false);
  });

  it("todo trecho da linha do tempo tem alvo", () => {
    topic?.beats.forEach((_, beat) => expect(TARGETS[beat]).toBeDefined());
  });
});
