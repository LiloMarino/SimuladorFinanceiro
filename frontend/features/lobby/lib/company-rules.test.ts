import { describe, expect, it } from "vitest";
import { botCompanyWarning } from "./company-rules";

describe("botCompanyWarning", () => {
  it("avisa a sala sem bot", () => {
    expect(botCompanyWarning(3, 0)).toBe("A sala não tem bot: nenhuma empresa de bot vai existir.");
  });

  it("avisa quantas empresas saem quando faltam bots", () => {
    expect(botCompanyWarning(3, 1)).toBe("A sala tem 1 bot: só 1 empresa de bot vai ser fundada.");
    expect(botCompanyWarning(3, 2)).toBe("A sala tem 2 bots: só 2 empresas de bot vão ser fundadas.");
  });

  it("fica calado quando a sala tem os bots pedidos", () => {
    expect(botCompanyWarning(2, 2)).toBeNull();
    expect(botCompanyWarning(0, 0)).toBeNull();
  });
});
