import { useEffect, useState, type RefObject } from "react";

/**
 * A altura do elemento, acompanhada enquanto ele muda de tamanho; `null` até a primeira medida.
 * `watch` refaz a ligação quando o elemento passa a existir ou deixa de existir.
 */
export function useElementHeight(ref: RefObject<HTMLElement | null>, watch: unknown): number | null {
  const [height, setHeight] = useState<number | null>(null);

  useEffect(() => {
    const element = ref.current;
    if (!element) return;
    const observer = new ResizeObserver(([entry]) => {
      if (entry) setHeight(entry.contentRect.height);
    });
    observer.observe(element);
    return () => observer.disconnect();
  }, [ref, watch]);

  return height;
}
