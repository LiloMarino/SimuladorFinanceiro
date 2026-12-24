import { describe, expect, it } from "vitest";
import { ACHIEVEMENT_TERMS, splitByTerms } from "./terms";

const [spec] = Object.values(
  import.meta.glob<string>("../../../../docs/openapi.json", { query: "?raw", import: "default", eager: true }),
);

describe("termos das conquistas", () => {
  it("cada termo que a API entrega tem explicação na tela", () => {
    const { components } = JSON.parse(spec ?? "") as {
      components: { schemas: { AchievementTerm: { enum: string[] } } };
    };

    expect(new Set(Object.keys(ACHIEVEMENT_TERMS))).toEqual(new Set(components.schemas.AchievementTerm.enum));
  });

  it("quebra a descrição nos trechos dos termos, na ordem da frase", () => {
    const parts = splitByTerms("Comece no Auxílio e termine no regime CLT.", [
      { text: "CLT", term: "clt" },
      { text: "Auxílio", term: "welfare" },
    ]);

    expect(parts).toEqual([
      { text: "Comece no " },
      { text: "Auxílio", term: "welfare" },
      { text: " e termine no regime " },
      { text: "CLT", term: "clt" },
      { text: "." },
    ]);
  });

  it("sem termo, a descrição sai inteira", () => {
    expect(splitByTerms("Compre sua primeira ação.", [])).toEqual([{ text: "Compre sua primeira ação." }]);
  });
});
