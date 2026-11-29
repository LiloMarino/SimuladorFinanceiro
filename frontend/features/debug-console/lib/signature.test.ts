import { describe, expect, it } from "vitest";
import type { DebugCommand } from "@/types";
import { argumentsSignature, currentSignature } from "./signature";

const addCash: DebugCommand = {
  name: "add_cash",
  help: "soma ao caixa",
  arguments: [
    { name: "jogador", help: "apelido", required: true, choices: null },
    { name: "valor", help: "em reais", required: true, choices: null },
    { name: "nota", help: "texto livre", required: false, choices: null },
  ],
};
const help: DebugCommand = { name: "help", help: "lista os comandos", arguments: [] };
const commands = [addCash, help];

describe("argumentsSignature", () => {
  it("marca o obrigatório com <> e o opcional com []", () => {
    expect(argumentsSignature(addCash)).toBe("<jogador> <valor> [nota]");
  });

  it("é nula sem argumentos", () => {
    expect(argumentsSignature(help)).toBeNull();
  });
});

describe("currentSignature", () => {
  const texts = (line: string) => currentSignature(line, commands).map((part) => part.text);
  const active = (line: string) => currentSignature(line, commands).find((part) => part.active)?.text;

  it("monta nome, obrigatórios e opcionais depois do nome do comando", () => {
    expect(texts("add_cash")).toEqual(["add_cash", "<jogador>", "<valor>", "[nota]"]);
  });

  it("não mostra nada antes do comando estar completo ou se ele for desconhecido", () => {
    expect(texts("add_c")).toEqual([]);
    expect(texts("")).toEqual([]);
    expect(texts("nada ")).toEqual([]);
  });

  it("destaca o argumento da palavra em curso", () => {
    expect(active("add_cash")).toBeUndefined();
    expect(active("add_cash ")).toBe("<jogador>");
    expect(active("add_cash mur")).toBe("<jogador>");
    expect(active("add_cash murilo ")).toBe("<valor>");
    expect(active("add_cash murilo 10 ")).toBe("[nota]");
  });

  it("não destaca nada além do último argumento", () => {
    expect(active("add_cash murilo 10 oi ")).toBeUndefined();
  });
});
