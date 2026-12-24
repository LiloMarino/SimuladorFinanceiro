import { describe, expect, it } from "vitest";
import { PATTERN_INFO, type PatternSide } from "./candle-patterns";
import { candleBoxes, DRAWING_WIDTH } from "./pattern-geometry";

const pages = import.meta.glob<string>("../../../docs/docs/referencia/indicadores-tecnicos.md", {
  query: "?raw",
  import: "default",
  eager: true,
});

const DOCS_SIDE: Record<PatternSide, string> = { up: "Alta", down: "Baixa", neutral: "Nenhum (indecisão)" };

/** As linhas da tabela "Padrão | Velas | Sugere" da documentação, com o número de velas sem o complemento. */
function documentedPatterns() {
  const [, table = ""] = Object.values(pages).join("").split("| Padrão | Velas | Sugere |");
  const [rows = ""] = table.trimStart().split(/\r?\n\r?\n/);
  return rows
    .split(/\r?\n/)
    .slice(1)
    .map((row) => row.split("|").map((cell) => cell.trim()))
    .map(([, name, candles = "", side]) => ({ name, candles: parseInt(candles), side }));
}

describe("fichas dos padrões de vela", () => {
  it("a tabela da documentação tem os mesmos padrões, na mesma ordem", () => {
    expect(documentedPatterns()).toEqual(
      Object.values(PATTERN_INFO).map(({ name, candles, side }) => ({
        name,
        candles: candles.length,
        side: DOCS_SIDE[side],
      })),
    );
  });

  it("cada desenho cabe no quadro, com as velas separadas", () => {
    for (const { candles } of Object.values(PATTERN_INFO)) {
      const boxes = candleBoxes(candles);
      expect(boxes[0]!.x - boxes[0]!.width / 2).toBeGreaterThan(0);
      expect(boxes.at(-1)!.x + boxes.at(-1)!.width / 2).toBeLessThan(DRAWING_WIDTH);
      boxes.slice(1).forEach((box, index) => expect(box.x - boxes[index]!.x).toBeGreaterThan(box.width));
    }
  });
});
