import { MIN_PRICE_HEIGHT, PRICE_HEIGHT, TIME_AXIS_HEIGHT, paneHeight } from "./chart-config";

/** A altura de cada painel do gráfico, em pixels: o preço e cada painel de indicador. */
export type PaneHeights = { price: number; panel: number };

/** A altura do gráfico do card: o preço fixo, os painéis e o eixo do tempo. */
export const cardChartHeight = (panels: number) => PRICE_HEIGHT + panels * paneHeight(panels) + TIME_AXIS_HEIGHT;

/**
 * Divide a altura medida do gráfico entre o preço e os painéis: o eixo do tempo fica de fora, cada
 * painel tem a altura de sempre e o preço leva o resto. Sem altura para o preço mínimo, todos
 * encolhem na mesma proporção.
 */
export function splitChartHeight(total: number, panels: number): PaneHeights {
  const panel = paneHeight(panels);
  const available = Math.max(total - TIME_AXIS_HEIGHT, 0);
  const price = Math.max(available - panels * panel, MIN_PRICE_HEIGHT);
  const shrink = Math.min(1, available / (price + panels * panel));
  return { price: price * shrink, panel: panel * shrink };
}
