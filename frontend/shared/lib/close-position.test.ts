import { describe, expect, it } from "vitest";
import type { Position } from "@/types";
import { closePositionFromState, closePositionOf, closePositionStateOf } from "./close-position";

const leverage = (side: "short" | "margin") => ({ side }) as NonNullable<Position["leverage"]>;

describe("encerramento da posição alavancada", () => {
  it("a vendida a descoberto se encerra comprando a quantidade inteira", () => {
    expect(closePositionOf({ size: "-100.0000", leverage: leverage("short") })).toEqual({
      action: "buy",
      quantity: "100",
    });
  });

  it("a comprada com margem se encerra vendendo a quantidade inteira", () => {
    expect(closePositionOf({ size: "250", leverage: leverage("margin") })).toEqual({
      action: "sell",
      quantity: "250",
    });
  });

  it("a posição sem operação alavancada não tem encerramento", () => {
    expect(closePositionOf({ size: "100", leverage: null })).toBeNull();
    expect(closePositionOf(undefined)).toBeNull();
  });

  it("o encerramento atravessa a navegação e volta igual", () => {
    const close = { action: "buy", quantity: "100" } as const;
    expect(closePositionFromState(closePositionStateOf(close))).toEqual(close);
  });

  it("estado de navegação de outro formato é abertura comum", () => {
    expect(closePositionFromState(null)).toBeNull();
    expect(closePositionFromState({ close: { action: "hold", quantity: "1" } })).toBeNull();
    expect(closePositionFromState({ other: 1 })).toBeNull();
  });
});
