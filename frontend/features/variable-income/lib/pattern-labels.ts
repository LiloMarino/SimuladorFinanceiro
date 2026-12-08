import { FIBONACCI_LEVELS } from "./chart-drawing";

/** Um nome de padrão: onde o marcador está (px no gráfico) e de que lado da vela o texto cai. */
export type LabelSlot = { key: string; x: number; y: number; width: number; above: boolean };

/** Um retângulo ocupado por outro texto do gráfico, em px. */
export type LabelBlock = { left: number; top: number; width: number; height: number };

const LABEL_HEIGHT = 18;
// O texto fica depois da seta: acima da vela ele sobe, abaixo ela desce
const ABOVE_OFFSET = 32;
const BELOW_OFFSET = 18;
const GAP = 4;
const MARKER_SIZE = 22;
const MARKER_HALF_WIDTH = 9;
const CHAR_WIDTH = 6.6;
const FIBONACCI_LABEL_WIDTH = 120;
const FIBONACCI_LEFT = 6;

/** A largura estimada do texto de um nome, na fonte dos marcadores. */
export const estimateLabelWidth = (text: string) => text.length * CHAR_WIDTH + 8;

function boxOf(slot: LabelSlot): LabelBlock {
  return {
    left: slot.x - slot.width / 2,
    top: slot.above ? slot.y - ABOVE_OFFSET : slot.y + BELOW_OFFSET,
    width: slot.width,
    height: LABEL_HEIGHT,
  };
}

// A seta (ou o ponto) de cada padrão ocupa o espaço junto da vela, tenha nome ou não
function markerBoxOf(slot: LabelSlot): LabelBlock {
  return {
    left: slot.x - MARKER_HALF_WIDTH,
    top: slot.above ? slot.y - MARKER_SIZE - 4 : slot.y + 4,
    width: MARKER_HALF_WIDTH * 2,
    height: MARKER_SIZE,
  };
}

const overlaps = (a: LabelBlock, b: LabelBlock) =>
  a.left < b.left + b.width + GAP &&
  b.left < a.left + a.width + GAP &&
  a.top < b.top + b.height + GAP &&
  b.top < a.top + a.height + GAP;

/**
 * As chaves cujo nome cabe dentro da área do gráfico (`plotWidth`, quando conhecida) sem encostar em outro nome
 * nem nos `blocks`, nem nas setas dos outros padrões. Os padrões mais à direita (os mais recentes) têm prioridade; o marcador de quem fica de fora
 * segue no gráfico.
 */
export function visibleLabelKeys(
  slots: LabelSlot[],
  blocks: LabelBlock[] = [],
  plotWidth = Number.POSITIVE_INFINITY,
): Set<string> {
  const placed: LabelBlock[] = [...blocks];
  const shown = new Set<string>();
  for (const slot of [...slots].sort((a, b) => b.x - a.x)) {
    const box = boxOf(slot);
    if (box.left < 0 || box.left + box.width > plotWidth) continue;
    if (placed.some((other) => overlaps(box, other))) continue;
    if (slots.some((other) => other !== slot && overlaps(box, markerBoxOf(other)))) continue;
    placed.push(box);
    shown.add(slot.key);
  }
  return shown;
}

/**
 * Onde ficam os rótulos de preço de cada Fibonacci. Cada par é a altura em px dos dois pontos do desenho;
 * o rótulo de um nível fica 2 px acima da linha dele, colado à esquerda.
 */
export function fibonacciBlocks(pairs: Array<[firstY: number, secondY: number]>): LabelBlock[] {
  return pairs.flatMap(([firstY, secondY]) =>
    FIBONACCI_LEVELS.map((level) => ({
      left: FIBONACCI_LEFT,
      top: secondY + (firstY - secondY) * level - 2 - 12,
      width: FIBONACCI_LABEL_WIDTH,
      height: LABEL_HEIGHT,
    })),
  );
}
