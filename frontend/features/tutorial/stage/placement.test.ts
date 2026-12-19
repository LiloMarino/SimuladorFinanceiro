import { describe, expect, it } from "vitest";
import { PATH_BAND, placePiece } from "./placement";

describe("placePiece", () => {
  it("centraliza abaixo do caminho a peça que cabe", () => {
    const { top, fits } = placePiece({ stageHeight: 500, pieceHeight: 300, targetY: 100 });

    expect(fits).toBe(true);
    expect(top).toBe(PATH_BAND + (500 - PATH_BAND - 300) / 2);
  });

  it("sobe a peça alta até o alvo ficar no terço de cima", () => {
    const { top, fits } = placePiece({ stageHeight: 500, pieceHeight: 800, targetY: 400 });

    expect(top).toBe(500 * 0.32 - 400);
    expect(fits).toBe(false);
  });

  it("não sobe além do que mostra o pé da peça", () => {
    const { top, fits } = placePiece({ stageHeight: 500, pieceHeight: 800, targetY: 780 });

    expect(top).toBe(500 - 800 - 16);
    expect(fits).toBe(true);
  });

  it("alvo no começo da peça alta mantém a peça em repouso abaixo do caminho", () => {
    expect(placePiece({ stageHeight: 500, pieceHeight: 800, targetY: 20 }).top).toBe(PATH_BAND + 4);
  });

  it("sem alvo a peça alta fica em repouso", () => {
    expect(placePiece({ stageHeight: 500, pieceHeight: 800, targetY: null }).top).toBe(PATH_BAND + 4);
  });
});
