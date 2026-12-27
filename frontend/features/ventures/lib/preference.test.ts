import { describe, expect, it } from "vitest";
import { preferenceLeftOf, preferenceShareNote, preferenceShareOf, rightsLeftOf } from "./preference";

const issuance = { closed_on: null, phase: "preference", my_rights: "322", my_bought: "22" };

describe("preferenceShareOf", () => {
  it("é o direito dividido pelas cotas da emissão", () => {
    expect(preferenceShareOf({ my_rights: "50", quotas: "500" })).toBe(0.1);
  });

  it("é zero sem direito ou sem cotas na emissão", () => {
    expect(preferenceShareOf({ my_rights: null, quotas: "500" })).toBe(0);
    expect(preferenceShareOf({ my_rights: "50", quotas: "0" })).toBe(0);
  });
});

describe("preferenceShareNote", () => {
  it("conta as cotas que faltam do direito e a parte do anúncio", () => {
    const note = preferenceShareNote({ my_rights: "50", my_bought: "20", quotas: "500" }, "cotas");

    expect(note).toBe("Comprar as 30 cotas que faltam do seu direito mantém a sua parte de 10,0%.");
  });
});

describe("rightsLeftOf", () => {
  it("desconta o que o jogador já comprou do direito", () => {
    expect(rightsLeftOf({ my_rights: "322", my_bought: "22" })).toBe(300);
  });

  it("é zero sem direito ou com o direito esgotado", () => {
    expect(rightsLeftOf({ my_rights: null, my_bought: null })).toBe(0);
    expect(rightsLeftOf({ my_rights: "10", my_bought: "12" })).toBe(0);
  });
});

describe("preferenceLeftOf", () => {
  it("é o direito restante na emissão aberta em preferência", () => {
    expect(preferenceLeftOf(issuance as never)).toBe(300);
  });

  it("é zero sem emissão, fora da preferência ou com a emissão encerrada", () => {
    expect(preferenceLeftOf(null)).toBe(0);
    expect(preferenceLeftOf({ ...issuance, phase: "open" } as never)).toBe(0);
    expect(preferenceLeftOf({ ...issuance, closed_on: "2026-01-02" } as never)).toBe(0);
  });
});
