import { OptionSelect, type SelectOption } from "@/shared/components/option-select";
import { PresetLevelBadge } from "@/shared/components/preset-level-badge";
import { PresetScoreHint } from "@/shared/components/preset-score-hint";
import { Field, FieldDescription, FieldLabel } from "@/shared/components/ui/field";
import { scoreText } from "@/shared/lib/strategy-presets";
import type { StrategyPreset } from "@/types";

/** A escolha que aparece quando os parâmetros não são os de nenhum preset. */
const CUSTOM = "custom";

type PresetPickerProps = {
  presets: StrategyPreset[];
  /** O preset cujos parâmetros estão no formulário; nenhum quando foram ajustados */
  selected: StrategyPreset | undefined;
  onSelect: (preset: StrategyPreset) => void;
};

/** A configuração pronta da estratégia: o nome, o nível e a nota de cada uma; escolher preenche os parâmetros. */
export function PresetPicker({ presets, selected, onSelect }: PresetPickerProps) {
  const options: SelectOption[] = presets.map((preset) => ({
    value: preset.key,
    label: preset.name,
    description: scoreText(preset),
    triggerLabel: `${preset.name} · ${scoreText(preset)}`,
    leading: <PresetLevelBadge level={preset.level} />,
  }));
  if (!selected) options.push({ value: CUSTOM, label: "Personalizado" });

  return (
    <Field>
      <FieldLabel htmlFor="bot-preset">
        Configuração <PresetScoreHint />
      </FieldLabel>
      <OptionSelect
        id="bot-preset"
        options={options}
        value={selected?.key ?? CUSTOM}
        onChange={(key) => {
          const preset = presets.find((p) => p.key === key);
          if (preset) onSelect(preset);
        }}
        search={false}
      />
      <FieldDescription>Preenche os parâmetros abaixo, que você ainda pode ajustar.</FieldDescription>
    </Field>
  );
}
