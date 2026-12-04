import { describe, expect, it } from "vitest";
import type { ChartDrawing } from "@/types";
import {
  FIBONACCI_LEVELS,
  channelParallel,
  clampIndex,
  distanceToSegment,
  fibonacciPrice,
  fromApi,
  hitTest,
  indexOfDay,
  measureRuler,
  segmentsOf,
  snapToCandle,
  toApi,
  translate,
} from "./chart-drawing";

const days = ["2020-01-02", "2020-01-03", "2020-01-06", "2020-01-07"];

describe("hit test", () => {
  const trend = [
    { x: 0, y: 0 },
    { x: 100, y: 0 },
  ];

  it("acerta a ponta antes do corpo", () => {
    expect(hitTest("trend", trend, 200, { x: 3, y: 2 })).toBe(0);
    expect(hitTest("trend", trend, 200, { x: 98, y: -4 })).toBe(1);
  });

  it("acerta o corpo a 6 px da linha e erra além disso", () => {
    expect(hitTest("trend", trend, 200, { x: 50, y: 6 })).toBe("body");
    expect(hitTest("trend", trend, 200, { x: 50, y: 7 })).toBeNull();
  });

  it("a horizontal vale na largura toda do painel", () => {
    expect(hitTest("horizontal", [{ x: 40, y: 30 }], 300, { x: 250, y: 33 })).toBe("body");
  });

  it("o retângulo se pega pelo interior", () => {
    const corners = [
      { x: 0, y: 0 },
      { x: 100, y: 100 },
    ];
    expect(hitTest("rectangle", corners, 200, { x: 50, y: 50 })).toBe("body");
    expect(hitTest("rectangle", corners, 200, { x: 150, y: 50 })).toBeNull();
  });

  it("o texto se pega pelo ponto e arrasta inteiro", () => {
    expect(hitTest("text", [{ x: 10, y: 10 }], 200, { x: 12, y: 12 })).toBe("body");
  });

  it("o canal acerta o traço paralelo", () => {
    const pixels = [
      { x: 0, y: 0 },
      { x: 100, y: 0 },
      { x: 50, y: 40 },
    ];
    expect(hitTest("channel", pixels, 200, { x: 70, y: 40 })).toBe("body");
  });
});

describe("geometria", () => {
  it("distância ao segmento limita no extremo", () => {
    expect(
      distanceToSegment({ x: 110, y: 0 }, [
        { x: 0, y: 0 },
        { x: 100, y: 0 },
      ]),
    ).toBe(10);
  });

  it("o paralelo do canal passa pelo terceiro ponto", () => {
    const [a, b] = channelParallel([
      { x: 0, y: 0 },
      { x: 100, y: 50 },
      { x: 50, y: 60 },
    ]);
    expect(a).toEqual({ x: 0, y: 35 });
    expect(b).toEqual({ x: 100, y: 85 });
  });

  it("o retângulo tem quatro lados e o Fibonacci, um traço por nível", () => {
    const two = [
      { x: 0, y: 0 },
      { x: 10, y: 10 },
    ];
    expect(segmentsOf("rectangle", two, 100)).toHaveLength(4);
    expect(segmentsOf("fibonacci", two, 100)).toHaveLength(FIBONACCI_LEVELS.length);
  });
});

describe("Fibonacci", () => {
  it("0 é o segundo ponto, 1 o primeiro e 0,5 o meio", () => {
    const first = { index: 0, price: 20 };
    const second = { index: 5, price: 10 };
    expect(fibonacciPrice(first, second, 0)).toBe(10);
    expect(fibonacciPrice(first, second, 1)).toBe(20);
    expect(fibonacciPrice(first, second, 0.5)).toBe(15);
    expect(fibonacciPrice(first, second, 0.618)).toBeCloseTo(16.18);
  });
});

describe("ímã", () => {
  const candle = { open: 10, high: 14, low: 9, close: 12 };

  it("gruda no valor da vela mais próximo do preço clicado", () => {
    expect(snapToCandle(candle, 13.2)).toBe(14);
    expect(snapToCandle(candle, 11.1)).toBe(12);
    expect(snapToCandle(candle, 8)).toBe(9);
    expect(snapToCandle(candle, 10.4)).toBe(10);
  });
});

describe("régua", () => {
  it("mede a variação em % e os pregões entre os pontos", () => {
    const result = measureRuler({ index: 2, price: 10 }, { index: 14, price: 12.5 });
    expect(result.changePct).toBeCloseTo(25);
    expect(result.sessions).toBe(12);
  });

  it("sobe e desce: a variação leva o sinal e os pregões, não", () => {
    const result = measureRuler({ index: 14, price: 20 }, { index: 4, price: 15 });
    expect(result.changePct).toBeCloseTo(-25);
    expect(result.sessions).toBe(10);
  });
});

describe("índice e data", () => {
  it("acha o pregão da data e, fora de pregão, o seguinte", () => {
    expect(indexOfDay(days, "2020-01-06")).toBe(2);
    expect(indexOfDay(days, "2020-01-04")).toBe(2);
    expect(indexOfDay(days, "2019-12-01")).toBe(0);
    expect(indexOfDay(days, "2021-01-01")).toBe(3);
  });

  it("mantém o índice dentro do histórico", () => {
    expect(clampIndex(days, -3)).toBe(0);
    expect(clampIndex(days, 9.4)).toBe(3);
    expect(clampIndex(days, 1.6)).toBe(2);
  });

  it("ida e volta pela data preserva o desenho", () => {
    const saved: ChartDrawing = {
      kind: "trend",
      points: [
        { date: "2020-01-02", price: 10 },
        { date: "2020-01-07", price: 12 },
      ],
      text: null,
    };
    const editor = fromApi(saved, days);
    expect(editor.points.map((p) => p.index)).toEqual([0, 3]);
    expect(toApi(editor, days)).toEqual(saved);
  });

  it("o texto leva a frase e a régua não se salva", () => {
    const note = { kind: "text" as const, points: [{ index: 1, price: 5 }], text: "Suporte" };
    expect(toApi(note, days)).toEqual({
      kind: "text",
      points: [{ date: "2020-01-03", price: 5 }],
      text: "Suporte",
    });
    expect(toApi({ kind: "ruler", points: [], text: null }, days)).toBeNull();
  });
});

describe("arrastar", () => {
  it("o corpo desloca todos os pontos pelo mesmo tanto", () => {
    const moved = translate(
      [
        { index: 1, price: 10 },
        { index: 3, price: 12 },
      ],
      { index: 2, price: 11 },
      { index: 5, price: 9 },
    );
    expect(moved).toEqual([
      { index: 4, price: 8 },
      { index: 6, price: 10 },
    ]);
  });
});
