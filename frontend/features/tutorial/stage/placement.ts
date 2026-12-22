/** Faixa de cima do palco, onde fica o caminho da peça, em px. */
export const PATH_BAND = 44;

// Respiro entre a peça e a borda de baixo do palco, em px
const BOTTOM_GAP = 28;
const BOTTOM_EDGE = 16;
// Onde o alvo fica na altura do palco quando a peça não cabe inteira
const TARGET_LINE = 0.32;
const TOP_GAP = 4;

export interface Placement {
  /** Distância do topo do palco ao topo da peça, em px. */
  top: number;
  /** A peça aparece inteira dentro do palco. */
  fits: boolean;
}

interface PlacementInput {
  stageHeight: number;
  pieceHeight: number;
  /** Centro do alvo, em px a partir do topo da peça; `null` quando a peça não tem alvo. */
  targetY: number | null;
}

/** A altura que uma peça pode ocupar para aparecer inteira no palco, em px. */
export const fitHeight = (stageHeight: number) => stageHeight - PATH_BAND - BOTTOM_GAP;

/** Peça que cabe fica centrada abaixo do caminho; a que não cabe sobe até o alvo ficar no terço de cima do palco. */
export function placePiece({ stageHeight, pieceHeight, targetY }: PlacementInput): Placement {
  if (pieceHeight <= fitHeight(stageHeight)) {
    return { top: Math.round(PATH_BAND + (stageHeight - PATH_BAND - pieceHeight) / 2), fits: true };
  }
  const resting = PATH_BAND + TOP_GAP;
  const lowest = stageHeight - pieceHeight - BOTTOM_EDGE;
  const top = targetY === null ? resting : Math.max(Math.min(resting, stageHeight * TARGET_LINE - targetY), lowest);
  return { top: Math.round(top), fits: top + pieceHeight <= stageHeight - BOTTOM_EDGE / 2 };
}
