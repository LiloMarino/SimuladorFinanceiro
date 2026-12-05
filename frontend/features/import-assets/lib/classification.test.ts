import { describe, expect, it } from "vitest";
import { changeSector, optionsWithChosen } from "./classification";

describe("changeSector", () => {
  it("zera o segmento ao trocar de setor", () => {
    expect(changeSector({ sector: "Bancos", segment: "Bancos de varejo" }, "Energia")).toEqual({
      sector: "Energia",
      segment: "",
    });
  });

  it("mantém o segmento ao escolher o mesmo setor", () => {
    const current = { sector: "Bancos", segment: "Bancos de varejo" };
    expect(changeSector(current, "Bancos")).toBe(current);
  });
});

describe("optionsWithChosen", () => {
  it("acrescenta o valor recém-criado ao fim da lista", () => {
    expect(optionsWithChosen(["A", "B"], "C").map((o) => o.value)).toEqual(["A", "B", "C"]);
  });

  it("não repete o valor que já está na lista e ignora o vazio", () => {
    expect(optionsWithChosen(["A", "B"], "B").map((o) => o.value)).toEqual(["A", "B"]);
    expect(optionsWithChosen(["A"], "").map((o) => o.value)).toEqual(["A"]);
  });
});
