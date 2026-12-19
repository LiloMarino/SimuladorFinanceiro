import { createContext, useContext, type RefObject } from "react";

export interface StageContextValue {
  /** Raiz que as medidas do cursor e do destaque usam: a peça em cena, ou o palco fora dela. */
  root: RefObject<HTMLDivElement | null>;
}

export const StageContext = createContext<StageContextValue | null>(null);

export function useStage() {
  const ctx = useContext(StageContext);
  if (!ctx) throw new Error("useStage must be used within TutorialStage");
  return ctx;
}
