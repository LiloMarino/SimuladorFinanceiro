import { useState } from "react";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { PresetLevelDot } from "@/shared/components/preset-level-badge";
import { PresetScoreHint } from "@/shared/components/preset-score-hint";
import { Field, FieldDescription, FieldLabel } from "@/shared/components/ui/field";
import { PresetOption } from "@/shared/components/ui/preset-option";
import { RadioGroup } from "@/shared/components/ui/radio-group";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { emptyLevelHint, LEVEL_LABEL, LEVELS, scoreRangeText, scoreText } from "@/shared/lib/strategy-presets";
import type { StrategyInfo, StrategyPresetLevel } from "@/types";

/** O valor da opção que vale quando os parâmetros não são os de nenhum preset. */
const CUSTOM = "custom";

type PresetPickerProps = {
  presets: StrategyInfo["presets"];
  /** O preset cujos parâmetros estão no formulário; nenhum quando foram ajustados */
  selected: StrategyInfo["presets"][number] | undefined;
  onSelect: (preset: StrategyInfo["presets"][number]) => void;
};

/**
 * A configuração pronta da estratégia: um segmento por nível, com quantas configurações ele tem,
 * e embaixo um cartão por configuração do nível, com a nota. Escolher preenche os parâmetros.
 */
export function PresetPicker({ presets, selected, onSelect }: PresetPickerProps) {
  // O nível que o jogador abriu para olhar; sem ele vale o nível da configuração escolhida
  const [browsed, setBrowsed] = useState<StrategyPresetLevel | null>(null);
  const level = browsed ?? selected?.level ?? null;

  const countAt = (target: StrategyPresetLevel) => presets.filter((preset) => preset.level === target).length;
  const cards = presets.filter((preset) => preset.level === level).sort((a, b) => b.score - a.score);

  return (
    <Field>
      <div className="flex items-baseline justify-between gap-2">
        <FieldLabel>
          Configuração <PresetScoreHint />
        </FieldLabel>
        <span className="text-xs text-muted-foreground">Nível pela nota nos testes</span>
      </div>

      <ToggleGroup
        variant="segmented"
        fill
        aria-label="Nível da configuração"
        value={level ? [level] : []}
        onValueChange={(values) => {
          const next = LEVELS.find((item) => item === values[0]);
          if (next) setBrowsed(next);
        }}
      >
        {LEVELS.map((item) => (
          <DisabledHint
            key={item}
            reason={countAt(item) > 0 ? null : emptyLevelHint(item)}
            className="min-w-0 grow basis-0"
          >
            <ToggleGroupItem
              value={item}
              disabled={countAt(item) === 0}
              leading={<PresetLevelDot level={countAt(item) > 0 ? item : null} />}
              count={countAt(item)}
            >
              {LEVEL_LABEL[item]}
            </ToggleGroupItem>
          </DisabledHint>
        ))}
      </ToggleGroup>

      <RadioGroup
        aria-label="Configuração"
        value={selected?.key ?? CUSTOM}
        onValueChange={(key) => {
          const preset = presets.find((item) => item.key === key);
          if (preset) onSelect(preset);
        }}
      >
        {!selected && (
          <PresetOption
            value={CUSTOM}
            name="Personalizado"
            description="Os parâmetros foram ajustados e não são mais os de uma configuração pronta; ela não tem nota."
            selected
            variant="custom"
          />
        )}
        {cards.map((preset) => (
          <PresetOption
            key={preset.key}
            value={preset.key}
            name={preset.name}
            score={scoreText(preset)}
            range={scoreRangeText(preset)}
            selected={preset.key === selected?.key}
          />
        ))}
      </RadioGroup>

      <FieldDescription>Preenche os parâmetros abaixo, que você ainda pode ajustar.</FieldDescription>
    </Field>
  );
}
