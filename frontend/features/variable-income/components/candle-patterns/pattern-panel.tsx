import { BookOpen, ChartCandlestick } from "lucide-react";
import { InfoHint } from "@/shared/components/info-hint";
import { Button } from "@/shared/components/ui/button";
import { usePatternCatalog } from "@/shared/hooks/usePatternCatalog";
import { Label } from "@/shared/components/ui/label";
import { Popover, PopoverContent } from "@/shared/components/ui/popover";
import { Switch } from "@/shared/components/ui/switch";
import type { CandlePattern } from "@/types";
import { PATTERN_INFO } from "@/shared/lib/candle-patterns";
import { LayerTrigger } from "../layer-trigger";
import { IndecisionHint } from "./pattern-controls";
import { PatternList } from "./pattern-list";

const CATALOG_SIZE = Object.keys(PATTERN_INFO).length;

interface PatternPanelProps {
  enabled: boolean;
  onEnabledChange: (enabled: boolean) => void;
  indecision: boolean;
  onIndecisionChange: (indecision: boolean) => void;
  /** Os padrões do período; a lista só existe com a camada ligada */
  patterns: CandlePattern[];
  activeDay: string | null;
  onSelect: (pattern: CandlePattern) => void;
}

/** A camada "Padrões de vela" da faixa: o liga/desliga, a dica e a lista do período. */
export function PatternPanel({
  enabled,
  onEnabledChange,
  indecision,
  onIndecisionChange,
  patterns,
  activeDay,
  onSelect,
}: PatternPanelProps) {
  const catalog = usePatternCatalog();
  return (
    <Popover>
      <LayerTrigger
        icon={<ChartCandlestick />}
        name="Padrões de vela"
        count={enabled ? patterns.length : 0}
        active={enabled}
      />
      <PopoverContent align="end" variant="flush" className="max-h-[min(80vh,520px)] w-96">
        {/* Liga e desliga */}
        <div className="flex items-center gap-2 border-b px-3.5 py-3">
          <Label htmlFor="candle-patterns-layer">Mostrar no gráfico</Label>
          <InfoHint label="O que são padrões de vela" topic="reading-candles">
            Formas de vela que costumam anteceder uma alta ou uma baixa. São dicas do histórico, não promessas.
          </InfoHint>
          <Switch
            id="candle-patterns-layer"
            size="sm"
            className="ml-auto"
            checked={enabled}
            onCheckedChange={onEnabledChange}
          />
        </div>

        {/* Velas de indecisão */}
        <div className="flex items-center gap-2 border-b px-3.5 py-3">
          <Label htmlFor="indecision-patterns-layer">Velas de indecisão</Label>
          <IndecisionHint />
          <Switch
            id="indecision-patterns-layer"
            size="sm"
            className="ml-auto"
            disabled={!enabled}
            checked={indecision}
            onCheckedChange={onIndecisionChange}
          />
        </div>

        {/* Catálogo */}
        <div className="border-b px-2 py-1.5">
          <Button variant="ghost" size="sm" className="w-full justify-start" onClick={() => catalog.open()}>
            <BookOpen />
            Catálogo dos {CATALOG_SIZE} padrões
          </Button>
        </div>

        {/* Lista do período */}
        <div className="min-h-0 overflow-y-auto pb-2">
          {!enabled ? (
            <p className="px-3.5 py-3 text-xs text-muted-foreground">
              Ligado, o gráfico marca as velas que formam um padrão e esta lista conta quantos acertaram.
            </p>
          ) : patterns.length === 0 ? (
            <p className="px-3.5 py-3 text-xs text-muted-foreground">Nenhum padrão de vela neste período.</p>
          ) : (
            <PatternList
              patterns={patterns}
              activeDay={activeDay}
              onSelect={onSelect}
              onCatalog={catalog.open}
              collapsible={false}
            />
          )}
        </div>
      </PopoverContent>
    </Popover>
  );
}
