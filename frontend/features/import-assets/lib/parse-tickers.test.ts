import { describe, expect, it } from "vitest";
import { parseTickers } from "./parse-tickers";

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
