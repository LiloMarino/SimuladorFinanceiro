import { describe, expect, it } from "vitest";
import { topicList } from "../lib/topics";
import {
  CONFIRM,
  FILLED,
  KIND_FINDER,
  LIMIT_FINDER,
  LIMIT_KIND,
  LIMIT_PRICE,
  MARKET_DEFAULT,
  SIZE,
  SIZE_FINDER,
  SUMMARY,
  TARGETS,
  WAITING,
} from "./limit-buy-script";

const topic = topicList.find((item) => item.id === "limit-buy");
const stepOf = (beat: number) => topic?.beats[beat]?.step;

// Raiz de mentira com botões por nome e campos por id
const buttons = [
  { textContent: "A mercado", ariaLabel: "A mercado" },
  { textContent: "Limitada", ariaLabel: "Limitada" },
];
const root = {
  querySelector: (selector: string) => (selector === "#order-limit" ? { id: "order-limit" } : null),
  querySelectorAll: () =>
    buttons.map((button) => ({
      textContent: button.textContent,
      getAttribute: (name: string) => (name === "aria-label" ? button.ariaLabel : null),
    })),
} as unknown as HTMLElement;

describe("passo a passo de comprar com ordem limitada", () => {
  it("cada trecho da animação pertence ao passo do texto que ele mostra", () => {
    expect(stepOf(MARKET_DEFAULT)).toBe(0);
    expect(stepOf(LIMIT_KIND)).toBe(1);
    expect([LIMIT_PRICE, SIZE].map(stepOf)).toEqual([2, 2]);
    expect(stepOf(SUMMARY)).toBe(3);
    expect([CONFIRM, WAITING, FILLED].map(stepOf)).toEqual([4, 4, 4]);
  });

  it("a boleta abre em A mercado, sem clique", () => {
    expect(TARGETS[MARKET_DEFAULT]?.click).toBeFalsy();
  });

  it("o passo 2 clica de fato em Limitada, e não em A mercado", () => {
    expect(TARGETS[LIMIT_KIND]?.click).toBe(true);
    expect(TARGETS[LIMIT_KIND]?.finder).toBe(KIND_FINDER);
    expect((KIND_FINDER(root) as unknown as { textContent: string } | null)?.textContent).toBe("Limitada");
  });

  it("o passo 3 clica nos campos de preço e de quantidade, onde a digitação acontece", () => {
    const field = (id: string) => ({ id, getAttribute: () => null }) as unknown as HTMLElement;
    const withId = (id: string) =>
      ({ querySelector: (selector: string) => (selector === `#${id}` ? field(id) : null) }) as unknown as HTMLElement;

    expect(LIMIT_FINDER(withId("order-limit"))?.id).toBe("order-limit");
    expect(SIZE_FINDER(withId("order-size"))?.id).toBe("order-size");
    expect(TARGETS[LIMIT_PRICE]?.click).toBe(true);
    expect(TARGETS[SIZE]?.click).toBe(true);
  });

  it("o passo 4 leva o cursor ao resumo da boleta e o destaca", () => {
    expect(TARGETS[SUMMARY]?.cursor).not.toBe(false);
    expect(TARGETS[SUMMARY]?.spotlight).not.toBe(false);
    expect(TARGETS[SUMMARY]?.click).toBeFalsy();
  });

  it("o passo 5 confirma e acompanha a ordem pendente até executar", () => {
    expect(TARGETS[CONFIRM]?.click).toBe(true);
    expect(TARGETS[WAITING]?.spotlight).not.toBe(false);
    expect(TARGETS[WAITING]?.also).toBeDefined();
    expect(TARGETS[FILLED]?.spotlight).toBe(false);
  });

  it("a ordem pendente acende o cartão Suas ordens e a linha dela no corpo do livro, e não a primeira linha que a cita", () => {
    const row = (textContent: string) => ({ textContent }) as HTMLElement;
    const strip = row("Lilo (você) Compra 100 a R$ 37,50");
    const bodyRow = row("Lilo 100 R$ 37,50");
    const other = row("Mercado 400 R$ 37,90");
    const root = {
      querySelectorAll: (selector: string) => (selector === "[data-book-row]" ? [strip, other, bodyRow] : []),
      querySelector: (selector: string) => (selector === 'section[aria-label="Suas ordens"]' ? strip : null),
    } as unknown as HTMLElement;

    expect(TARGETS[WAITING]?.finder(root)).toBe(strip);
    expect(TARGETS[WAITING]?.also?.(root)).toBe(bodyRow);
  });

  it("todo trecho da linha do tempo tem alvo", () => {
    topic?.beats.forEach((_, beat) => expect(TARGETS[beat]).toBeDefined());
  });
});
