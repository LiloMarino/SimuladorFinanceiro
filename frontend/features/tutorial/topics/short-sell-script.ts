import { bySelector, buttonNamed, byId, lastButtonStartingWith, summaryWithLabel } from "../stage/targets";
import type { Target } from "../stage/stage-kit";

// Trechos da linha do tempo (índices de `beats` da entrada `short-sell` em topics.ts)
/** Clique em "Vender". */
export const SELL = 0;
/** Clique no campo de quantidade e digitação da quantidade. */
export const SIZE = 1;
/** O resumo: garantia em caixa, aluguel de um mês e chamada de margem. */
export const GUARANTEE = 2;
export const CONFIRM = 3;
/** O diálogo de confirmação, com os proventos que o jogador paga e o exemplo de risco. */
export const DIALOG = 4;
/** O gráfico da ação, com a linha da chamada e a zona hachurada acima dela. */
export const CHART = 5;
/** A escada de preços, com o ganho ou a perda em cada parada. */
export const LADDER = 6;

export const SELL_FINDER = buttonNamed("Vender");
export const SIZE_FINDER = byId("order-size");
export const SIZE_TEXT = "100";

/** O que o cursor e o holofote apontam em cada trecho; o diálogo, o gráfico e a escada se explicam sozinhos, sem cursor. */
export const TARGETS: Record<number, Target> = {
  [SELL]: { id: "sell", finder: SELL_FINDER, click: true, spotlight: false },
  [SIZE]: { id: "size", finder: SIZE_FINDER, at: [0.3, 0.5], click: true },
  [GUARANTEE]: { id: "guarantee", finder: summaryWithLabel("Garantia em caixa"), at: [0.8, 0.5] },
  [CONFIRM]: { id: "submit", finder: lastButtonStartingWith("Vender a descoberto"), click: true },
  [DIALOG]: { id: "dialog", finder: bySelector('[data-slot="alert-dialog-content"]'), cursor: false, spotlight: false },
  [CHART]: { id: "chart", finder: bySelector("canvas"), cursor: false, spotlight: false },
  [LADDER]: {
    id: "ladder",
    finder: bySelector('[aria-label^="Quanto você ganha"]'),
    cursor: false,
    spotlight: false,
  },
};
