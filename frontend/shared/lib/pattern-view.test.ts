import { describe, expect, it } from "vitest";
import type { CandlePattern } from "@/types";
import { PATTERN_INFO } from "./candle-patterns";
import {
  baselineComparison,
  displayPatternDays,
  hitRate,
  nextScaleWithPatterns,
  patternOn,
  patternsSince,
  periodScore,
  shownPatterns,
} from "./pattern-view";

const pattern = (end: string, hit: boolean | null, start = end): CandlePattern => ({
  code: "hammer",
  start,
  end,
  direction: "up",
  change_5d: hit === null ? null : 0.02,
  hit,
});

const shaped = (code: CandlePattern["code"], end: string, start = end): CandlePattern => ({
  ...pattern(end, null, start),
  code,
  direction: PATTERN_INFO[code].side,
});

describe("pattern view", () => {
  it("recorta os padrões do período pelo dia em que terminam", () => {
    const all = [pattern("2024-01-02", true), pattern("2024-02-10", false), pattern("2024-03-01", null)];
    expect(patternsSince(all, "2024-02-01").map((p) => p.end)).toEqual(["2024-02-10", "2024-03-01"]);
    expect(patternsSince(all, null)).toHaveLength(3);
  });

  it("mostra as velas de indecisão só quando o jogador as liga, em qualquer escolha de quais mostrar", () => {
    const hammer = pattern("2024-01-02", true);
    const doji = shaped("doji", "2024-01-05");
    expect(shownPatterns([hammer, doji], "all", false)).toEqual([hammer]);
    expect(shownPatterns([hammer, doji], "all", true)).toEqual([hammer, doji]);
    expect(shownPatterns([hammer, doji], "strong", true)).toEqual([doji]);
  });

  it("filtra pela confiabilidade escolhida", () => {
    const low = shaped("hammer", "2024-01-02");
    const medium = shaped("bullish_engulfing", "2024-01-09");
    const high = shaped("morning_star", "2024-01-16");
    const all = [low, medium, high];
    expect(shownPatterns(all, "strong", false)).toEqual([high]);
    expect(shownPatterns(all, "medium", false)).toEqual([medium, high]);
    expect(shownPatterns(all, "all", false)).toEqual(all);
  });

  it("toda ficha tem confiabilidade, alta em todos os de 3 ou mais velas", () => {
    for (const { reliability, candles } of Object.values(PATTERN_INFO)) {
      expect(["high", "medium", "low"]).toContain(reliability);
      expect(reliability === "high").toBe(candles.length >= 3);
    }
  });

  it("entre os que dividem uma vela, fica o mais confiável", () => {
    const star = shaped("morning_star", "2024-01-04", "2024-01-02");
    const engulfing = shaped("bullish_engulfing", "2024-01-05", "2024-01-04");
    expect(shownPatterns([star, engulfing], "all", false)).toEqual([star]);
  });

  it("no empate de confiabilidade, fica o de mais velas", () => {
    const threeMethods = shaped("rising_three_methods", "2024-01-08", "2024-01-02");
    const star = shaped("evening_star", "2024-01-10", "2024-01-08");
    expect(shownPatterns([threeMethods, star], "all", false)).toEqual([threeMethods]);
  });

  it("no empate de confiabilidade e de velas, fica o mais recente", () => {
    const older = shaped("bullish_harami", "2024-01-03", "2024-01-02");
    const newer = shaped("bearish_harami", "2024-01-04", "2024-01-03");
    expect(shownPatterns([older, newer], "all", false)).toEqual([newer]);
  });

  it("o de indecisão perde a vela para qualquer outro", () => {
    const doji = shaped("doji", "2024-01-03");
    const harami = shaped("bullish_harami", "2024-01-03", "2024-01-02");
    expect(shownPatterns([harami, doji], "all", true)).toEqual([harami]);
  });

  it("vizinhos sem vela em comum continuam os dois, e o descartado não esconde ninguém", () => {
    const first = shaped("bullish_engulfing", "2024-01-03", "2024-01-02");
    const second = shaped("bearish_engulfing", "2024-01-05", "2024-01-04");
    expect(shownPatterns([first, second], "all", false)).toEqual([first, second]);

    // O do meio perde para a estrela, e o terceiro, que só dividia vela com ele, fica
    const low = shaped("hammer", "2024-01-01");
    const middle = shaped("bullish_engulfing", "2024-01-02", "2024-01-01");
    const star = shaped("morning_star", "2024-01-04", "2024-01-02");
    expect(shownPatterns([low, middle, star], "all", false)).toEqual([low, star]);
  });

  it("compara o acerto com o de um pregão qualquer para o mesmo lado, com a sorte da amostra", () => {
    const stats = { code: "hammer", checked: 400, hits: 240 } as const;
    const baseline = { checked: 1000, up: 550, down: 450 };
    expect(baselineComparison(stats, baseline, "up")).toEqual({ rate: 0.55, sessions: 1000, verdict: "better" });
    expect(baselineComparison(stats, baseline, "down")?.verdict).toBe("better");
    expect(baselineComparison({ ...stats, hits: 200 }, baseline, "up")?.verdict).toBe("worse");
    expect(baselineComparison({ ...stats, hits: 220 }, baseline, "up")?.verdict).toBe("same");
    // Os mesmos 60% em 20 casos cabem na sorte; 80% já não cabem
    expect(baselineComparison({ ...stats, checked: 20, hits: 12 }, baseline, "up")?.verdict).toBe("luck");
    expect(baselineComparison({ ...stats, checked: 20, hits: 16 }, baseline, "up")?.verdict).toBe("better");
  });

  it("sem amostra do padrão ou do ativo não compara", () => {
    const stats = { code: "hammer", checked: 9, hits: 9 } as const;
    expect(baselineComparison(stats, { checked: 1000, up: 550, down: 450 }, "up")).toBeNull();
    expect(baselineComparison({ ...stats, checked: 10 }, { checked: 9, up: 5, down: 4 }, "up")).toBeNull();
  });

  it("conta só os padrões com desfecho no placar do período", () => {
    const score = periodScore([pattern("2024-01-02", true), pattern("2024-01-05", false), pattern("2024-01-09", null)]);
    expect(score).toEqual({ hits: 1, checked: 2 });
  });

  it("só dá a taxa de acerto a partir de 10 ocorrências", () => {
    expect(hitRate({ code: "hammer", checked: 9, hits: 9 })).toBeNull();
    expect(hitRate({ code: "hammer", checked: 10, hits: 6 })).toBe(0.6);
  });

  it("acha o padrão de várias velas por qualquer dia dele", () => {
    const engulfing = pattern("2023-12-27", true, "2023-12-26");
    expect(patternOn([engulfing], "2023-12-26")).toBe(engulfing);
    expect(patternOn([engulfing], "2023-12-28")).toBeUndefined();
  });

  it("sugere o primeiro período maior que tem padrões", () => {
    const counts: Record<string, number> = { "1m": 0, "3m": 0, "1a": 14 };
    expect(nextScaleWithPatterns(["1m", "3m", "1a"], "1m", (scale) => counts[scale] ?? 0)).toEqual({
      scale: "1a",
      count: 14,
    });
    expect(nextScaleWithPatterns(["1m", "3m", "1a"], "1a", (scale) => counts[scale] ?? 0)).toBeNull();
  });

  it("escreve os dias do padrão", () => {
    expect(displayPatternDays({ start: "2024-01-14", end: "2024-01-14" })).toBe("14 jan");
    expect(displayPatternDays({ start: "2023-12-26", end: "2023-12-27" })).toBe("26–27 dez");
    expect(displayPatternDays({ start: "2023-12-29", end: "2024-01-02" })).toBe("29 dez – 02 jan");
  });
});
