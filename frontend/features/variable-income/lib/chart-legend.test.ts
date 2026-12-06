import { describe, expect, it } from "vitest";
import { closeChange } from "./chart-legend";

describe("variação do fechamento na legenda da vela", () => {
  it("sobe contra o fechamento anterior, não contra a abertura do dia", () => {
    const change = closeChange(10.5, 10);
    expect(change?.share).toBeCloseTo(0.05);
    expect(change?.tone).toBe("up");
  });

  it("cai quando o fechamento fica abaixo do anterior", () => {
    const change = closeChange(9.5, 10);
    expect(change?.share).toBeCloseTo(-0.05);
    expect(change?.tone).toBe("down");
  });

  it("fechar igual ao anterior não leva cor", () => {
    expect(closeChange(10, 10)).toEqual({ share: 0, tone: "flat" });
  });

  it("sem pregão anterior não há variação", () => {
    expect(closeChange(10, undefined)).toBeNull();
  });
});
