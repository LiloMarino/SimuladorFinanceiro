import { useEffect, useRef, type RefObject } from "react";
import type { ISeriesApi, SeriesType } from "lightweight-charts";
import { OrderLinesPrimitive, type OrderLineColors } from "../lib/order-lines-primitive";
import { ORDER_LINE_TOKEN, type OrderLine, type OrderLineKind } from "../lib/order-lines";

const KINDS = Object.keys(ORDER_LINE_TOKEN) as OrderLineKind[];

/** As cores do tema que o canvas lê: os tokens das linhas, o fundo do card e o texto. */
function themeColors(): OrderLineColors {
  const style = getComputedStyle(document.documentElement);
  const read = (token: string, fallback: string) => style.getPropertyValue(token).trim() || fallback;
  return {
    lines: Object.fromEntries(KINDS.map((kind) => [kind, read(ORDER_LINE_TOKEN[kind], "#4a5568")])) as Record<
      OrderLineKind,
      string
    >,
    card: read("--card", "#ffffff"),
    text: read("--foreground", "#1a1f2b"),
  };
}

/**
 * Liga a camada das ordens à série de preço que está no ar. Quando `chartKey` muda o gráfico
 * foi recriado e a camada é ligada de novo à série nova; este efeito vem depois do que cria o gráfico.
 */
export function useOrderLines(
  series: RefObject<ISeriesApi<SeriesType> | null>,
  chartKey: string,
  lines: OrderLine[],
  todayPrice: number,
) {
  const attached = useRef<{ series: ISeriesApi<SeriesType>; primitive: OrderLinesPrimitive } | null>(null);

  useEffect(() => {
    const current = series.current;
    if (!current) return;
    if (attached.current?.series !== current) {
      const primitive = new OrderLinesPrimitive(themeColors());
      current.attachPrimitive(primitive);
      attached.current = { series: current, primitive };
    }
    attached.current.primitive.setLines(lines, todayPrice);
    // O gráfico novo é sinalizado por `chartKey`; `series` muda de identidade a cada render
    // oxlint-disable-next-line react-hooks/exhaustive-deps
  }, [chartKey, lines, todayPrice]);
}
