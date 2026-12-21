import { createContext } from "react";
import type { CandlePatternCode } from "@/types";

export interface PatternCatalogContextValue {
  /** Abre o catálogo de padrões de vela na página do padrão pedido; sem pedido, na grade de cartas. */
  open: (code?: CandlePatternCode) => void;
}

export const PatternCatalogContext = createContext<PatternCatalogContextValue | null>(null);
