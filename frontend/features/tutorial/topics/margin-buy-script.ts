import { bySelector, byId, cardWithText, lastButtonStartingWith } from "../stage/targets";
import type { Target } from "../stage/stage-kit";

// Trechos da linha do tempo (índices de `beats` da entrada `margin-buy` em topics.ts)
/** Clique no interruptor "Comprar com margem". */
export const MARGIN_ON = 0;
/** Clique no campo de quantidade e digitação da quantidade. */
export const SIZE = 1;
/** O quadro Margem: empréstimo, juros de um mês e chamada de margem. */
export const LOAN = 2;
export const CONFIRM = 3;
/** O diálogo de confirmação, com o valor, o empréstimo e o exemplo de risco. */
export const DIALOG = 4;
/** O gráfico da ação, com a linha da chamada e a zona hachurada abaixo dela. */
export const CHART = 5;
/** A escada de preços, com o ganho ou a perda em cada parada. */
export const LADDER = 6;

export const MARGIN_FINDER = byId("order-margin");
export const SIZE_FINDER = byId("order-size");
export const SIZE_TEXT = "100";

const SUBMIT_FINDER = lastButtonStartingWith("Comprar com margem");

/** O que o cursor e o holofote apontam em cada trecho; o diálogo, o gráfico e a escada se explicam sozinhos, sem cursor. */
export const TARGETS: Record<number, Target> = {
  [MARGIN_ON]: { id: "margin", finder: MARGIN_FINDER, click: true },
  [SIZE]: { id: "size", finder: SIZE_FINDER, at: [0.3, 0.5], click: true },
  [LOAN]: { id: "loan", finder: cardWithText("a corretora empresta"), at: [0.8, 0.5] },
  [CONFIRM]: { id: "submit", finder: SUBMIT_FINDER, click: true },
  [DIALOG]: { id: "dialog", finder: bySelector('[data-slot="alert-dialog-content"]'), cursor: false, spotlight: false },
  [CHART]: { id: "chart", finder: bySelector("canvas"), cursor: false, spotlight: false },
  [LADDER]: {
    id: "ladder",
    finder: bySelector('[aria-label^="Quanto você ganha"]'),
    cursor: false,
    spotlight: false,
  },
};
