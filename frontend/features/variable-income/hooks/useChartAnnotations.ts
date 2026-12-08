import { useEffect, useRef, type RefObject } from "react";
import {
  createSeriesMarkers,
  type IChartApi,
  type ISeriesApi,
  type ISeriesMarkersPluginApi,
  type SeriesMarker,
  type SeriesType,
  type Time,
} from "lightweight-charts";
import type { Anchor } from "../lib/chart-drawing";
import { ChartOverlay, type OverlayShape } from "../lib/chart-overlay";
import { estimateLabelWidth, fibonacciBlocks, visibleLabelKeys, type LabelSlot } from "../lib/pattern-labels";

/** O que desenhar em cada série; o que falta (ou vem vazio) sai do gráfico. */
export interface Annotations {
  markers: SeriesMarker<Time>[];
  /** Por chave de série: `price`, `rsi`, `macd` e `average`. */
  shapes: Record<string, OverlayShape[]>;
  /** Onde cada nome de marcador cai: a faixa de preço do pregão e os Fibonacci que ocupam a esquerda do gráfico. */
  labelContext: { ranges: Map<string, { high: number; low: number }>; fibonacci: Array<[Anchor, Anchor]> };
}

interface ChartRefs {
  chart: RefObject<IChartApi | null>;
  /** Por chave, a série em que a anotação se liga; lida na hora, porque o gráfico é recriado. */
  series: Record<string, () => ISeriesApi<SeriesType> | null | undefined>;
}

interface Attached {
  chart: IChartApi;
  overlays: Map<string, { series: ISeriesApi<SeriesType>; overlay: ChartOverlay }>;
  markers: ISeriesMarkersPluginApi<Time> | null;
}

/** Os marcadores com o nome só onde ele cabe; o marcador de quem fica sem nome segue no gráfico. */
function fittingMarkers(chart: IChartApi, price: ISeriesApi<SeriesType>, { markers, labelContext }: Annotations) {
  const timeScale = chart.timeScale();
  const slots: LabelSlot[] = [];
  for (const marker of markers) {
    if (!marker.id || !marker.text) continue;
    const range = typeof marker.time === "string" ? labelContext.ranges.get(marker.time) : undefined;
    const above = marker.position === "aboveBar";
    const x = timeScale.timeToCoordinate(marker.time);
    const y = range ? price.priceToCoordinate(above ? range.high : range.low) : null;
    if (x === null || y === null) continue;
    slots.push({ key: marker.id, x, y, width: estimateLabelWidth(marker.text), above });
  }
  const guides = labelContext.fibonacci.flatMap(([first, second]): Array<[number, number]> => {
    const firstY = price.priceToCoordinate(first.price);
    const secondY = price.priceToCoordinate(second.price);
    return firstY === null || secondY === null ? [] : [[firstY, secondY]];
  });
  const shown = visibleLabelKeys(slots, fibonacciBlocks(guides), timeScale.width());
  return markers.map((marker) =>
    marker.id && marker.text && !shown.has(marker.id) ? { ...marker, text: "" } : marker,
  );
}

/**
 * Aplica marcadores e overlays ao gráfico que está no ar. Quando `chartKey` muda o gráfico foi
 * recriado: o que estava ligado a ele se foi com ele, e as anotações são ligadas de novo à
 * série nova. Este efeito vem depois do que cria o gráfico.
 */
export function useChartAnnotations(refs: ChartRefs, chartKey: string, annotations: Annotations) {
  const attached = useRef<Attached | null>(null);

  useEffect(() => {
    const chart = refs.chart.current;
    if (!chart) return;
    if (attached.current?.chart !== chart) attached.current = { chart, overlays: new Map(), markers: null };
    const state = attached.current;

    for (const [key, seriesOf] of Object.entries(refs.series)) {
      const series = seriesOf();
      if (!series) continue;
      const known = state.overlays.get(key);
      let entry = known?.series === series ? known : undefined;
      if (!entry) {
        const background = getComputedStyle(document.documentElement).getPropertyValue("--card").trim();
        entry = { series, overlay: new ChartOverlay(background || "#ffffff") };
        series.attachPrimitive(entry.overlay);
        state.overlays.set(key, entry);
      }
      entry.overlay.setShapes(annotations.shapes[key] ?? []);
    }

    const price = refs.series.price?.();
    if (!price) return;
    state.markers ??= createSeriesMarkers(price, []);
    const markers = state.markers;
    // Os nomes se redistribuem quando o zoom, a rolagem ou o tamanho do gráfico movem os marcadores
    const refresh = () => markers.setMarkers(fittingMarkers(chart, price, annotations));
    refresh();
    const timeScale = chart.timeScale();
    timeScale.subscribeVisibleLogicalRangeChange(refresh);
    const observer = new ResizeObserver(refresh);
    observer.observe(chart.chartElement());
    return () => {
      timeScale.unsubscribeVisibleLogicalRangeChange(refresh);
      observer.disconnect();
    };
    // O gráfico novo é sinalizado por `chartKey`; `refs` muda de identidade a cada render
    // oxlint-disable-next-line react-hooks/exhaustive-deps
  }, [chartKey, annotations]);
}
