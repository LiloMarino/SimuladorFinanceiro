import { describe, expect, it } from "vitest";
import { preferenceShareNote, preferenceShareOf } from "./fund-preference";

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
    const note = preferenceShareNote({ my_rights: "50", my_bought: "20", quotas: "500" });

    expect(note).toBe("Comprar as 30 cotas que faltam do seu direito mantém a sua parte de 10,0%.");
  });
});
