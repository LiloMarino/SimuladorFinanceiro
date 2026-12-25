import { describe, expect, it } from "vitest";
import { guidedTutorials } from "./index";

const numbers = (text: string): string[] => text.match(/-?\d[\d.,]*%?/g) ?? [];

describe("guidedTutorials", () => {
  it.each(guidedTutorials.map((meta) => [meta.title, meta] as const))(
    "%s: o fecho traz conta nova, e não a do último objetivo, que aparece logo acima",
    async (_title, meta) => {
      const script = await meta.load();
      const last = script.objectives.at(-1)?.completed() ?? "";
      const finish = numbers(script.finish());

      expect(last).not.toBe("");
      expect(numbers(last).filter((value) => finish.includes(value))).toEqual([]);
    },
  );
});
