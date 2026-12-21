import { useState, type PropsWithChildren } from "react";
import type { CandlePatternCode } from "@/types";
import { PatternCatalogContext } from "@/shared/context/pattern-catalog";
import { useTutorial } from "@/shared/hooks/useTutorial";
import { PatternCatalogDialog } from "../components/pattern-catalog-dialog";

/** O catálogo de padrões de vela, aberto de qualquer tela: da camada de padrões do gráfico e do desafio da vela. */
export function PatternCatalogProvider({ children }: PropsWithChildren) {
  const [isOpen, setIsOpen] = useState(false);
  const [code, setCode] = useState<CandlePatternCode | null>(null);
  const tutorial = useTutorial();

  const open = (requested?: CandlePatternCode) => {
    setCode(requested ?? null);
    setIsOpen(true);
  };

  // O tópico do Como jogar abre no lugar do catálogo: as duas janelas não se empilham
  const learn = () => {
    setIsOpen(false);
    tutorial.open("reading-candles");
  };

  return (
    <PatternCatalogContext.Provider value={{ open }}>
      {children}
      <PatternCatalogDialog open={isOpen} code={code} onOpenChange={setIsOpen} onSelect={setCode} onLearn={learn} />
    </PatternCatalogContext.Provider>
  );
}
