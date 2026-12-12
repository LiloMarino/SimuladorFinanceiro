import { describe, expect, it } from "vitest";
import type { StateRules } from "@/types";
import { openingName, redrawnName, switchedName } from "./state-company-names";

const CBRS = { name: "Combustíveis do Brasil", ticker: "CBRS3" };
const PNAC = { name: "Petróleo Nacional", ticker: "PNAC3" };
const ELNO = { name: "Centrais Elétricas do Norte", ticker: "ELNO3" };

const rules = {
  levers: [
    { lever: "FUEL", free_names: [CBRS, PNAC] },
    { lever: "ENERGY", free_names: [ELNO] },
    { lever: "BANK", free_names: [] },
  ],
} as unknown as StateRules;

describe("openingName", () => {
  it("abre com um par sorteado da alavanca", () => {
    expect(openingName(rules, "FUEL", () => 0)).toEqual(CBRS);
    expect(openingName(rules, "FUEL", () => 0.99)).toEqual(PNAC);
  });

  it("sem par livre os campos abrem vazios", () => {
    expect(openingName(rules, "BANK")).toEqual({ name: "", ticker: "" });
  });
});

describe("switchedName", () => {
  it("o par sorteado acompanha a nova alavanca", () => {
    expect(switchedName(rules, "ENERGY", CBRS)).toEqual(ELNO);
  });

  it("o nome digitado fica e o ticker sorteado troca", () => {
    expect(switchedName(rules, "ENERGY", { name: "Minha Estatal", ticker: "CBRS3" })).toEqual({
      name: "Minha Estatal",
      ticker: "ELNO3",
    });
  });

  it("o ticker digitado fica e o nome sorteado troca", () => {
    expect(switchedName(rules, "ENERGY", { name: "Combustíveis do Brasil", ticker: "MINE3" })).toEqual({
      name: "Centrais Elétricas do Norte",
      ticker: "MINE3",
    });
  });

  it("o digitado nos dois campos fica inteiro", () => {
    const typed = { name: "Minha Estatal", ticker: "MINE3" };
    expect(switchedName(rules, "ENERGY", typed)).toEqual(typed);
  });

  it("alavanca sem par livre esvazia o sorteado e mantém o digitado", () => {
    expect(switchedName(rules, "BANK", CBRS)).toEqual({ name: "", ticker: "" });
    expect(switchedName(rules, "BANK", { name: "Minha Estatal", ticker: "CBRS3" })).toEqual({
      name: "Minha Estatal",
      ticker: "",
    });
  });
});

describe("redrawnName", () => {
  it("o dado troca os dois campos por outro par da alavanca", () => {
    expect(redrawnName(rules, "FUEL", CBRS, () => 0)).toEqual(PNAC);
    expect(redrawnName(rules, "FUEL", PNAC, () => 0.99)).toEqual(CBRS);
  });

  it("o dado troca até o que foi digitado", () => {
    expect(redrawnName(rules, "FUEL", { name: "Minha Estatal", ticker: "MINE3" }, () => 0)).toEqual(CBRS);
  });

  it("com um par livre só, o dado devolve o mesmo", () => {
    expect(redrawnName(rules, "ENERGY", ELNO)).toEqual(ELNO);
  });

  it("sem par livre o que está na tela fica", () => {
    const typed = { name: "Minha Estatal", ticker: "MINE3" };
    expect(redrawnName(rules, "BANK", typed)).toEqual(typed);
  });
});
