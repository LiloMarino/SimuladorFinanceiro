import type { Finder } from "./targets";

export interface Rect {
  x: number;
  y: number;
  width: number;
  height: number;
}

/** Posição do alvo em px, a partir do canto da raiz e recortada pela raiz; `null` quando o `finder` não o acha. */
export function measureRect(root: HTMLElement, finder: Finder): Rect | null {
  const element = finder(root);
  if (!element) return null;
  const box = element.getBoundingClientRect();
  const origin = root.getBoundingClientRect();
  // Alvo mais largo que a peça (linha de tabela rolável) é medido só no trecho que a peça mostra
  const left = Math.max(box.left, origin.left);
  const top = Math.max(box.top, origin.top);
  const right = Math.min(box.left + box.width, origin.left + origin.width);
  const bottom = Math.min(box.top + box.height, origin.top + origin.height);
  return { x: left - origin.left, y: top - origin.top, width: right - left, height: bottom - top };
}

/** Lê o alvo uma única vez, `delay` ms depois de chamada, e entrega a medida a `publish`; devolve o cancelamento. */
export function measureOnce(read: () => Rect | null, publish: (rect: Rect) => void, delay: number) {
  const timer = setTimeout(() => {
    const rect = read();
    if (rect) publish(rect);
  }, delay);
  return () => clearTimeout(timer);
}
