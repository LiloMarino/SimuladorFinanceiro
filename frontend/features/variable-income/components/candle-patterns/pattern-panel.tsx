import { ChartCandlestick } from "lucide-react";
import { InfoHint } from "@/shared/components/info-hint";
import { Label } from "@/shared/components/ui/label";
import { Popover, PopoverContent } from "@/shared/components/ui/popover";
import { Switch } from "@/shared/components/ui/switch";
import type { CandlePattern } from "@/types";
import { LayerTrigger } from "../layer-trigger";
import { PatternList } from "./pattern-list";

interface PatternPanelProps {
  enabled: boolean;
  onEnabledChange: (enabled: boolean) => void;
  /** Os padrões do período; a lista só existe com a camada ligada */
  patterns: CandlePattern[];
  activeDay: string | null;
  onSelect: (pattern: CandlePattern) => void;
}

/** A camada "Padrões de vela" da faixa: o liga/desliga, a dica e a lista do período. */
export function PatternPanel({ enabled, onEnabledChange, patterns, activeDay, onSelect }: PatternPanelProps) {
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

        {/* Lista do período */}
        <div className="min-h-0 overflow-y-auto pb-2">
          {!enabled ? (
            <p className="px-3.5 py-3 text-xs text-muted-foreground">
              Ligado, o gráfico marca as velas que formam um padrão e esta lista conta quantos acertaram.
            </p>
          ) : patterns.length === 0 ? (
            <p className="px-3.5 py-3 text-xs text-muted-foreground">Nenhum padrão de vela neste período.</p>
          ) : (
            <PatternList patterns={patterns} activeDay={activeDay} onSelect={onSelect} collapsible={false} />
          )}
        </div>
      </PopoverContent>
    </Popover>
  );
}
