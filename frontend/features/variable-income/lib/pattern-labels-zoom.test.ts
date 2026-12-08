import { describe, expect, it } from "vitest";
import { estimateLabelWidth, visibleLabelKeys, type LabelSlot } from "./pattern-labels";

const slot = (key: string, x: number): LabelSlot => ({
  key,
  x,
  y: 100,
  width: estimateLabelWidth("Martelo"),
  above: true,
});

describe("zoom e nomes dos padrões", () => {
  it("o nome escondido volta quando o zoom afasta os marcadores", () => {
    const crowded = [slot("antigo", 100), slot("novo", 145)];
    const zoomed = [slot("antigo", 100), slot("novo", 345)];

    expect(visibleLabelKeys(crowded)).toEqual(new Set(["novo"]));
    expect(visibleLabelKeys(zoomed, [], 400)).toEqual(new Set(["antigo", "novo"]));
  });
});
