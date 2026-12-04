import { describe, expect, it } from "vitest";
import type { AssetCorporateEvent, CandlePattern, News } from "@/types";
import {
  corporateShapes,
  crossoverShapes,
  newsShapes,
  patternMarkers,
  patternShapes,
  type AnnotationColors,
} from "./chart-annotations";

const colors: AnnotationColors = { up: "g", down: "r", neutral: "n", band: "b", dividend: "p", split: "d" };
const phrases = { up: "sobe", down: "desce" };

const pattern = (end: string, direction: CandlePattern["direction"], start = end): CandlePattern => ({
  code: direction === "up" ? "hammer" : direction === "down" ? "shooting_star" : "doji",
  start,
  end,
  direction,
  change_5d: null,
  hit: null,
});

const days = ["01", "02", "03", "04", "05", "06", "07", "08"].map((d) => `2024-01-${d}`);
const line = (...values: number[]) => values.map((value, index) => ({ date: days[index]!, value }));

describe("chart annotations", () => {
  it("põe o rótulo verde embaixo, o vermelho em cima e o cinza no doji", () => {
    const markers = patternMarkers(
      [pattern(days[0]!, "up"), pattern(days[1]!, "down"), pattern(days[2]!, "neutral")],
      colors,
    );
    expect(markers.map((m) => [m.position, m.color, m.text])).toEqual([
      ["belowBar", "g", "Martelo"],
      ["aboveBar", "r", "Estrela cadente"],
      ["aboveBar", "n", "Doji"],
    ]);
  });

  it("faixa só nos padrões de várias velas e contorno dos 5 pregões do padrão em foco", () => {
    const multi = pattern(days[1]!, "up", days[0]);
    const single = pattern(days[2]!, "up");
    const shapes = patternShapes([multi, single], single, days, colors);
    expect(shapes).toEqual([
      { kind: "band", from: days[0]!, to: days[1]!, color: "b" },
      { kind: "outline", from: days[3]!, to: days[7]!, color: "g" },
    ]);
  });

  it("contorna só os pregões que existem depois do padrão", () => {
    const last = pattern(days[7]!, "up");
    expect(patternShapes([last], last, days, colors)).toEqual([]);
  });

  it("círculo em cada cruzamento e a frase só no último", () => {
    const shapes = crossoverShapes(line(1, 3, 1, 3), line(2, 2, 2, 2), null, phrases, colors);
    expect(shapes.map((s) => s.kind)).toEqual(["circle", "circle", "circle", "note"]);
    expect(shapes.at(-1)).toMatchObject({ kind: "note", text: "sobe", time: days[3]! });
  });

  it("ignora os cruzamentos de antes do período", () => {
    const shapes = crossoverShapes(line(1, 3, 1, 3), line(2, 2, 2, 2), days[3]!, phrases, colors);
    expect(shapes.map((s) => s.kind)).toEqual(["circle", "note"]);
  });

  it("põe o selo P e D só nos dias que o gráfico tem", () => {
    const event = (ex_date: string, kind: AssetCorporateEvent["kind"]): AssetCorporateEvent => ({
      ex_date,
      kind,
      value: "1",
      before_match: false,
      shares: null,
      shares_after: null,
      received: null,
    });

    const shapes = corporateShapes(
      [event(days[0]!, "DIVIDEND"), event(days[1]!, "SPLIT"), event("2023-12-01", "DIVIDEND")],
      days,
      colors,
    );

    expect(shapes).toEqual([
      { kind: "badge", time: days[0], letter: "P", color: "p" },
      { kind: "badge", time: days[1], letter: "D", color: "d" },
    ]);
  });

  describe("selos de notícia", () => {
    const headline = (id: number, news_date: string, change_pct: number | null): News => ({
      id,
      news_date,
      news_type: "STRONG_MOVE",
      headline: `Manchete ${id}`,
      dek: null,
      tickers: ["PETR4"],
      party_abbrs: [],
      change_pct,
    });
    const dividend: AssetCorporateEvent = {
      ex_date: days[1]!,
      kind: "DIVIDEND",
      value: "1",
      before_match: false,
      shares: null,
      shares_after: null,
      received: null,
    };

    it("põe um selo N por pregão, verde na alta, vermelho na queda e neutro sem variação", () => {
      const shapes = newsShapes(
        [headline(1, days[0]!, 4.2), headline(2, days[2]!, -3.1), headline(3, days[3]!, null)],
        [],
        days,
        colors,
      );

      expect(shapes).toEqual([
        { kind: "badge", time: days[0], letter: "N", color: "g", lift: 0 },
        { kind: "badge", time: days[2], letter: "N", color: "r", lift: 0 },
        { kind: "badge", time: days[3], letter: "N", color: "n", lift: 0 },
      ]);
    });

    it("com várias no dia, o rótulo traz o total e a cor vem da maior variação em módulo", () => {
      const shapes = newsShapes(
        [headline(1, days[0]!, 1.5), headline(2, days[0]!, -6), headline(3, days[0]!, null)],
        [],
        days,
        colors,
      );

      expect(shapes).toEqual([{ kind: "badge", time: days[0], letter: "3", color: "r", lift: 0 }]);
    });

    it("a partir de dez manchetes o rótulo vira 9+", () => {
      const many = Array.from({ length: 10 }, (_, index) => headline(index, days[0]!, 1));
      expect(newsShapes(many, [], days, colors)[0]).toMatchObject({ letter: "9+" });
    });

    it("empilha o selo acima do de provento no mesmo pregão", () => {
      const shapes = newsShapes([headline(1, days[0]!, 2), headline(2, days[1]!, 2)], [dividend], days, colors);

      expect(shapes.map((shape) => shape.kind === "badge" && shape.lift)).toEqual([0, 1]);
    });

    it("deixa de fora os dias que o gráfico não tem", () => {
      expect(newsShapes([headline(1, "2023-12-01", 2)], [], days, colors)).toEqual([]);
    });
  });
});
