import { describe, expect, it } from "vitest";
import * as metrics from "./profession-metrics";

const entries = Object.entries(metrics);

describe("profession metrics", () => {
  it("expõe as métricas da profissão", () => {
    expect(entries.length).toBeGreaterThan(20);
  });

  it.each(entries)("%s traz a descrição curta, a definição, o exemplo e a leitura", (_name, info) => {
    expect(info.label.length).toBeGreaterThan(0);
    expect(info.description.length).toBeGreaterThan(0);
    expect(info.definition.length).toBeGreaterThan(0);
    expect(info.example.startsWith("Ex.:")).toBe(true);
    expect(info.reading.length).toBeGreaterThan(0);
  });
});
