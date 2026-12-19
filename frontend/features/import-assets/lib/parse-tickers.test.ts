import { describe, expect, it } from "vitest";
import { addTickers, closeDraft, parseTickers } from "./parse-tickers";

describe("parseTickers", () => {
  it("separa por vírgula, tira os espaços e põe em maiúsculas", () => {
    expect(parseTickers("bbdc4, wege3 ,XXXX9")).toEqual(["BBDC4", "WEGE3", "XXXX9"]);
  });

  it("descarta vazios e repetidos mantendo a ordem da primeira aparição", () => {
    expect(parseTickers("PETR4,, VALE3 , petr4,")).toEqual(["PETR4", "VALE3"]);
  });

  it("devolve a lista vazia para o campo em branco", () => {
    expect(parseTickers("  , ")).toEqual([]);
  });

  it("mantém o código de um só como lista de um", () => {
    expect(parseTickers("btc-usd")).toEqual(["BTC-USD"]);
  });
});

describe("addTickers", () => {
  it("junta o texto aos códigos fechados sem repetir", () => {
    expect(addTickers(["PETR4"], "vale3, petr4")).toEqual(["PETR4", "VALE3"]);
  });

  it("mantém os fechados quando o texto está vazio", () => {
    expect(addTickers(["PETR4"], " ")).toEqual(["PETR4"]);
  });
});

describe("closeDraft", () => {
  it("fecha o que vem antes da última vírgula e deixa o resto em digitação", () => {
    expect(closeDraft([], "PETR4, VAL")).toEqual({ codes: ["PETR4"], draft: "VAL" });
  });

  it("sem vírgula, tudo continua em digitação", () => {
    expect(closeDraft(["PETR4"], "vale")).toEqual({ codes: ["PETR4"], draft: "vale" });
  });

  it("a vírgula no fim fecha o código e esvazia o campo", () => {
    expect(closeDraft(["PETR4"], "vale3,")).toEqual({ codes: ["PETR4", "VALE3"], draft: "" });
  });
});
