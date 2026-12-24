import { Controller, useWatch, type UseFormReturn } from "react-hook-form";
import { Copy, Trash2 } from "lucide-react";
import { BotNameField } from "@/shared/components/bot-name-field";
import { ColorSwatchPicker } from "@/shared/components/color-swatch-picker";
import { OptionSelect } from "@/shared/components/option-select";
import { PlayerAvatar } from "@/shared/components/player-avatar";
import { StrategyParamsForm } from "@/shared/components/strategy-params-form";
import { Button } from "@/shared/components/ui/button";
import { Field, FieldDescription, FieldLabel } from "@/shared/components/ui/field";
import { drawBotName, isDrawnName, namingChanged } from "@/shared/lib/bot-names";
import { PLAYER_SWATCHES, playerOwners } from "@/shared/lib/player-colors";
import { GROUP_SECTION } from "@/shared/lib/strategy-groups";
import { defaultValues, draftErrors, toDraft, type ParamDraft } from "@/shared/lib/strategy-params";
import { moneyToBody } from "@/shared/lib/utils/money-field";
import type { BotTicker, StrategyGroup, StrategyInfo } from "@/types";
import type { BacktestFormValues } from "../lib/form";

const GROUPS: StrategyGroup[] = ["reference", "tactic"];

type ParticipantEditorProps = {
  form: UseFormReturn<BacktestFormValues>;
  index: number;
  strategies: StrategyInfo[];
  tickerOptions: BotTicker[];
  canDuplicate: boolean;
  onDuplicate: () => void;
  onRemove: () => void;
};

/** Edita uma estratégia participante ao lado da lista: tipo, nome, cor e parâmetros. */
export function ParticipantEditor({
  form,
  index,
  strategies,
  tickerOptions,
  canDuplicate,
  onDuplicate,
  onRemove,
}: ParticipantEditorProps) {
  const participants = useWatch({ control: form.control, name: "participants" });
  const startingCash = useWatch({ control: form.control, name: "startingCash" });
  const participant = participants[index];
  const strategy = strategies.find((s) => s.key === participant?.strategyKey) ?? strategies[0];
  if (!participant || !strategy) return null;

  const draft = participant.drafts[strategy.key] ?? toDraft(defaultValues(strategy));
  const others = participants.filter((_, other) => other !== index);
  const takenNames = others.map((o) => o.nickname);
  const path = `participants.${index}` as const;

  const pickStrategy = (key: string) => {
    const next = strategies.find((s) => s.key === key);
    if (!next || next.key === strategy.key) return;
    form.setValue(`${path}.strategyKey`, next.key);
    // O nome sorteado acompanha a estratégia; o digitado fica
    if (isDrawnName(participant.nickname, strategy)) {
      form.setValue(`${path}.nickname`, drawBotName(next, takenNames, participant.drafts[next.key] ?? {}), {
        shouldValidate: true,
      });
    }
  };

  const setDraft = (next: ParamDraft) => {
    form.setValue(`${path}.drafts`, { ...participant.drafts, [strategy.key]: next }, { shouldValidate: true });
    // O nome sorteado acompanha os parâmetros que o nome pede; o digitado fica
    if (namingChanged(strategy, draft, next) && isDrawnName(participant.nickname, strategy)) {
      form.setValue(`${path}.nickname`, drawBotName(strategy, takenNames, next), { shouldValidate: true });
    }
  };

  return (
    <div className="grid content-start gap-4">
      {/* Prévia e ações */}
      <div className="flex items-center gap-3">
        <PlayerAvatar nickname={participant.nickname} color={participant.color} bot size="lg" />
        <div className="grid min-w-0 flex-1 gap-0.5">
          <span className="truncate text-base font-semibold">{participant.nickname.trim() || "Sem nome"}</span>
          <span className="text-xs text-muted-foreground">Assim ela aparece no gráfico e no ranking</span>
        </div>
        <Button type="button" variant="outline" size="sm" disabled={!canDuplicate} onClick={onDuplicate}>
          <Copy />
          Duplicar
        </Button>
        <Button type="button" variant="outline-destructive-icon" size="sm" onClick={onRemove}>
          <Trash2 />
          Remover
        </Button>
      </div>

      {/* Estratégia */}
      <Field>
        <FieldLabel>Estratégia</FieldLabel>
        <OptionSelect
          value={strategy.key}
          options={GROUPS.flatMap((group) =>
            strategies
              .filter((s) => s.group === group)
              .map((s) => ({ value: s.key, label: s.name, group: GROUP_SECTION[group].title })),
          )}
          onChange={pickStrategy}
          aria-label="Estratégia"
          className="w-full"
        />
        <FieldDescription>{strategy.summary}</FieldDescription>
      </Field>

      {/* Nome */}
      <Controller
        control={form.control}
        name={`${path}.nickname`}
        render={({ field, fieldState }) => (
          <BotNameField
            id={`participant-${index}-nickname`}
            value={field.value}
            onChange={field.onChange}
            onBlur={field.onBlur}
            error={fieldState.error}
            help="Da lista da estratégia; é o nome no gráfico e no ranking."
            onDraw={() =>
              form.setValue(`${path}.nickname`, drawBotName(strategy, [...takenNames, participant.nickname], draft), {
                shouldValidate: true,
              })
            }
          />
        )}
      />

      {/* Cor */}
      <Field>
        <FieldLabel>Cor</FieldLabel>
        <ColorSwatchPicker
          colors={PLAYER_SWATCHES}
          taken={playerOwners(others)}
          value={participant.color}
          onChange={(next) => form.setValue(`${path}.color`, next, { shouldValidate: true })}
          columns={6}
          label="Cor da estratégia"
        />
        <FieldDescription>As esmaecidas já são de outra estratégia.</FieldDescription>
      </Field>

      {/* Parâmetros */}
      <StrategyParamsForm
        key={strategy.key}
        strategy={strategy}
        draft={draft}
        saved={{}}
        compareToDefault
        errors={draftErrors(strategy.params, draft)}
        tickerOptions={tickerOptions}
        cash={moneyToBody(startingCash)}
        cashLabel="o saldo inicial"
        headerAction={
          <Button
            type="button"
            variant="link-muted"
            size="sm"
            onClick={() => setDraft(toDraft(defaultValues(strategy)))}
          >
            Restaurar padrão
          </Button>
        }
        onChange={setDraft}
      />
    </div>
  );
}
