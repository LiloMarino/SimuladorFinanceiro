import { useLayoutEffect, useState } from "react";
import { useVirtualizer } from "@tanstack/react-virtual";

const ROW_HEIGHT = 61;
// Linhas extras de cada lado da janela, para a rolagem rápida não mostrar vazio
const OVERSCAN = 10;
// Altura da janela até o navegador medir a real (primeiro desenho)
const INITIAL_VIEWPORT_HEIGHT = 1080;

/** O contêiner que rola a página: o ancestral mais próximo da tabela com rolagem vertical. */
function findScrollParent(element: Element | null): HTMLElement | null {
  // O contêiner da própria tabela só rola na horizontal
  const container = element?.closest("[data-slot=table-container]") ?? element;
  for (let node = container?.parentElement; node; node = node.parentElement) {
    const { overflowY } = getComputedStyle(node);
    if (overflowY === "auto" || overflowY === "scroll") return node;
  }
  return null;
}

type VirtualRows<T> = {
  /** `ref` (callback) do `<tr>` espaçador do começo da lista: marca onde ela começa e leva a altura das linhas acima da janela */
  markStart: (element: HTMLTableRowElement | null) => void;
  /** Linhas dentro da janela, na ordem de `rows`; `index` é a posição em `rows` */
  items: { row: T; index: number }[];
  /** Altura das linhas acima e abaixo da janela */
  spaceBefore: number;
  spaceAfter: number;
  /** `ref` de cada linha desenhada: a altura medida substitui a estimada */
  measureRow: (element: HTMLTableRowElement | null) => void;
};

/**
 * Janela de linhas de uma tabela que rola com a página: só as linhas visíveis (mais a folga)
 * viram `<tr>`, e o resto vira altura de espaçador. Desligada, devolve todas as linhas.
 * A tabela mora dentro do contêiner de rolagem do layout, e `markStart` fica na primeira linha
 * da lista (a posição dela no contêiner é o `scrollMargin` do virtualizador).
 */
export function useVirtualRows<T>(rows: readonly T[], getKey: (row: T) => string, enabled: boolean): VirtualRows<T> {
  const [start, setStart] = useState<HTMLTableRowElement | null>(null);
  const [scrollMargin, setScrollMargin] = useState(0);

  // O resultado do virtualizador fica neste hook: só valores simples saem dele
  // oxlint-disable-next-line react/incompatible-library
  const virtualizer = useVirtualizer({
    count: enabled ? rows.length : 0,
    getScrollElement: () => findScrollParent(start),
    estimateSize: () => ROW_HEIGHT,
    getItemKey: (index) => getKey(rows[index] as T),
    overscan: OVERSCAN,
    scrollMargin,
    initialRect: { width: 0, height: INITIAL_VIEWPORT_HEIGHT },
  });

  // O começo da lista muda quando o que está acima dela cresce ou quebra linha
  useLayoutEffect(() => {
    const scroller = findScrollParent(start);
    if (!enabled || !start || !scroller) return;
    const measure = () => {
      const offset = start.getBoundingClientRect().top - scroller.getBoundingClientRect().top + scroller.scrollTop;
      setScrollMargin(Math.round(offset));
    };
    const observer = new ResizeObserver(measure);
    observer.observe(scroller);
    for (const child of scroller.children) observer.observe(child);
    return () => observer.disconnect();
  }, [enabled, start]);

  if (!enabled) {
    return {
      markStart: setStart,
      items: rows.map((row, index) => ({ row, index })),
      spaceBefore: 0,
      spaceAfter: 0,
      measureRow: () => {},
    };
  }

  const virtualItems = virtualizer.getVirtualItems();
  const first = virtualItems[0];
  const last = virtualItems.at(-1);
  return {
    markStart: setStart,
    items: virtualItems.map(({ index }) => ({ row: rows[index] as T, index })),
    spaceBefore: first ? first.start - scrollMargin : 0,
    spaceAfter: last ? virtualizer.getTotalSize() - (last.end - scrollMargin) : 0,
    measureRow: virtualizer.measureElement,
  };
}
