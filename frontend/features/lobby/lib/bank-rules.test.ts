import { describe, expect, it } from "vitest";
import { botBankWarning } from "./bank-rules";

describe("botBankWarning", () => {
  it("avisa a sala sem bot", () => {
    expect(botBankWarning(3, 0)).toBe("A sala não tem bot: nenhum banco de bot vai existir.");
  });

  it("avisa quantos bancos saem quando faltam bots", () => {
    expect(botBankWarning(3, 1)).toBe("A sala tem 1 bot: só 1 banco de bot vai ser fundado.");
    expect(botBankWarning(3, 2)).toBe("A sala tem 2 bots: só 2 bancos de bot vão ser fundados.");
  });

  it("fica calado quando a sala tem os bots pedidos", () => {
    expect(botBankWarning(2, 2)).toBeNull();
    expect(botBankWarning(0, 4)).toBeNull();
    expect(botBankWarning(0, 0)).toBeNull();
  });
});
