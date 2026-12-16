import { describe, expect, it } from "vitest";
import { medalConditionText, medalStepText } from "./medals";

describe("medalhas dos cenários", () => {
  it("cada condição vira texto legível", () => {
    expect(medalConditionText({ kind: "NETWORTH_ABOVE", value: "100000" })).toMatch(
      /^patrimônio acima de R\$\s100\.000$/,
    );
    expect(medalConditionText({ kind: "BEATS_CDI", value: null })).toBe("bater o CDI");
    expect(medalConditionText({ kind: "MAX_DRAWDOWN_BELOW", value: "0.2" })).toBe("queda máxima de até 20%");
  });

  it("o degrau junta as condições com vírgula e 'e'", () => {
    expect(medalStepText({ tier: "SILVER", conditions: [{ kind: "BEATS_CDI", value: null }] })).toBe("Bater o CDI");
    expect(
      medalStepText({
        tier: "GOLD",
        conditions: [
          { kind: "BEATS_CDI", value: null },
          { kind: "MAX_DRAWDOWN_BELOW", value: "0.1" },
        ],
      }),
    ).toBe("Bater o CDI e queda máxima de até 10%");
  });
});
