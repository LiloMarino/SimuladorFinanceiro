import { BookOpen, ChartCandlestick, ChevronDown } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Field, FieldContent, FieldDescription, FieldLabel } from "@/shared/components/ui/field";
import { Popover, PopoverContent, PopoverTrigger } from "@/shared/components/ui/popover";
import { Switch } from "@/shared/components/ui/switch";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { usePatternCatalog } from "@/shared/hooks/usePatternCatalog";
import type { CandlePattern, IndicatorSettings } from "@/types";
import { LayerTrigger } from "../layer-trigger";
import { PatternList } from "./pattern-list";

type PatternStrength = IndicatorSettings["pattern_strength"];

/** As escolhas de "Quais mostrar", cada uma com a frequência com que as marcas aparecem. */
const STRENGTHS: { value: PatternStrength; label: string; description: string }[] = [
  { value: "strong", label: "Fortes", description: "Só os de confiabilidade alta, cerca de 1 a cada 16 velas" },
  { value: "medium", label: "Principais", description: "Confiabilidade média e alta, cerca de 1 a cada 9 velas" },
  { value: "all", label: "Todos", description: "Qualquer confiabilidade, cerca de 1 a cada 5 velas" },
];

interface PatternPanelProps {
  enabled: boolean;
  onEnabledChange: (enabled: boolean) => void;
  strength: PatternStrength;
  onStrengthChange: (strength: PatternStrength) => void;
  indecision: boolean;
  onIndecisionChange: (indecision: boolean) => void;
  /** Os padrões do período, contados no botão com a camada ligada */
  patterns: CandlePattern[];
  activeDay: string | null;
  onSelect: (pattern: CandlePattern) => void;
  /** Na faixa da tela cheia o painel traz também a lista do período; no cartão ela fica abaixo do gráfico */
  layer: boolean;
}

/** A camada "Padrões de vela" do gráfico: o botão e o painel com o liga/desliga e o catálogo. */
export function PatternPanel({
  enabled,
  onEnabledChange,
  strength,
  onStrengthChange,
  indecision,
  onIndecisionChange,
  patterns,
  activeDay,
  onSelect,
  layer,
}: PatternPanelProps) {
  const catalog = usePatternCatalog();
  const count = enabled ? patterns.length : 0;
  const chosen = STRENGTHS.find((option) => option.value === strength);
  return (
    <Popover>
      {layer ? (
        <LayerTrigger icon={<ChartCandlestick />} name="Padrões de vela" count={count} active={enabled} />
      ) : (
        <PopoverTrigger render={<Button variant="outline-toggle" size="sm" />}>
          <ChartCandlestick />
          Padrões de vela
          {count > 0 && (
            <Badge variant="info" size="sm" numeric>
              {count}
            </Badge>
          )}
          <ChevronDown />
        </PopoverTrigger>
      )}
      <PopoverContent align="end" variant="flush" className="max-h-[min(80vh,520px)] w-96">
        {/* Liga e desliga */}
        <div className="grid gap-3 border-b px-3.5 py-3">
          <Field orientation="horizontal">
            <FieldContent>
              <FieldLabel htmlFor="candle-patterns-layer">Mostrar no gráfico</FieldLabel>
              <FieldDescription>Formas que costumam anteceder alta ou baixa</FieldDescription>
            </FieldContent>
            <Switch id="candle-patterns-layer" size="sm" checked={enabled} onCheckedChange={onEnabledChange} />
          </Field>
          <Field data-disabled={!enabled}>
            <FieldLabel id="candle-patterns-strength">Quais mostrar</FieldLabel>
            <ToggleGroup
              variant="segmented"
              size="sm"
              fill
              aria-labelledby="candle-patterns-strength"
              disabled={!enabled}
              value={[strength]}
              onValueChange={(values) => values[0] && onStrengthChange(values[0] as PatternStrength)}
            >
              {STRENGTHS.map((option) => (
                <ToggleGroupItem key={option.value} value={option.value}>
                  {option.label}
                </ToggleGroupItem>
              ))}
            </ToggleGroup>
            <FieldDescription>{chosen?.description}</FieldDescription>
          </Field>
          <Field orientation="horizontal" data-disabled={!enabled}>
            <FieldContent>
              <FieldLabel htmlFor="indecision-patterns-layer">Velas de indecisão</FieldLabel>
              <FieldDescription>Doji e pião, cerca de 1 em cada 6 pregões</FieldDescription>
            </FieldContent>
            <Switch
              id="indecision-patterns-layer"
              size="sm"
              disabled={!enabled}
              checked={indecision}
              onCheckedChange={onIndecisionChange}
            />
          </Field>
        </div>

        {/* Catálogo */}
        <div className="px-2 py-1.5">
          <Button variant="ghost" size="sm" className="w-full justify-start" onClick={() => catalog.open()}>
            <BookOpen />
            Catálogo de padrões
          </Button>
        </div>

        {/* Lista do período */}
        {layer && (
          <div className="min-h-0 overflow-y-auto border-t pb-2">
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
        )}
      </PopoverContent>
    </Popover>
  );
}
