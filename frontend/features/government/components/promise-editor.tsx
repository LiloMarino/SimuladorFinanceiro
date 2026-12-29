import { useState } from "react";
import { Field, FieldDescription, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { OptionSelect } from "@/shared/components/option-select";
import { Slider } from "@/shared/components/ui/slider";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { normalizeNumberString } from "@/shared/lib/utils";
import { displayList, displayMoneyCompact } from "@/shared/lib/utils/display";
import { formatMoney } from "@/shared/lib/utils/format";
import type { PromisesPanel } from "@/types";
import { isRaise, isSpending, SPENDING_LABEL } from "@/shared/lib/spending-kinds";
import { generalLabel, isGeneral, percentLabel, RATE_SLIDER_STEP, rateToFraction } from "../lib/government";
import { TAX_PRICE, TAX_SUMMARY } from "../lib/government-metrics";
import { spendingValue } from "../lib/spending";
import type { PromiseDraft, PromiseOption } from "../lib/promises";
import { TaxPriceHint } from "./tax-price-hint";

const WHOLE_SECTOR = "all";
const SPENDING_SLIDER_STEP = 0.1;

type Mode = "general" | "spending" | "sector";

type PromiseEditorProps = {
  draft: PromiseDraft;
  panel: PromisesPanel;
  /** As medidas que as outras promessas da lista já ocupam */
  taken: Set<string>;
  disabled: boolean;
  onChange: (draft: PromiseDraft) => void;
};

/** Edita uma promessa da lista: um imposto geral ou uma medida de gasto com alvo, ou a isenção de um setor ou segmento. */
export function PromiseEditor({ draft, panel, taken, disabled, onChange }: PromiseEditorProps) {
  const mode: Mode = draft.sector !== null ? "sector" : isSpending(draft.kind) ? "spending" : "general";
  const option = panel.options.find((candidate) => candidate.kind === draft.kind);

  const changeMode = (next: Mode) => {
    if (next === mode) return;
    if (next === "sector") {
      onChange({ kind: "SECTOR_EXEMPT", target: null, sector: panel.sectors[0]?.name ?? null, segment: null });
      return;
    }
    const family = panel.options.filter((candidate) => isSpending(candidate.kind) === (next === "spending"));
    const first = family.find((candidate) => !taken.has(candidate.kind)) ?? family[0];
    if (first) onChange({ kind: first.kind, target: first.baseline, sector: null, segment: null });
  };

  return (
    <div className="grid gap-3.5">
      <ToggleGroup
        variant="segmented"
        aria-label="Tipo de promessa"
        className="w-full"
        value={[mode]}
        disabled={disabled}
        onValueChange={(values) => values[0] && changeMode(values[0] as Mode)}
      >
        <ToggleGroupItem value="general" className="flex-1">
          Imposto geral
        </ToggleGroupItem>
        <ToggleGroupItem value="spending" className="flex-1" data-guided-target="promise-spending">
          Gasto público
        </ToggleGroupItem>
        <ToggleGroupItem value="sector" className="flex-1">
          Isentar um setor
        </ToggleGroupItem>
      </ToggleGroup>

      {mode !== "sector" && option && (
        <GeneralFields
          spending={mode === "spending"}
          draft={draft}
          option={option}
          panel={panel}
          taken={taken}
          disabled={disabled}
          onChange={onChange}
        />
      )}
      {mode === "sector" && <SectorFields draft={draft} panel={panel} disabled={disabled} onChange={onChange} />}
    </div>
  );
}

type GeneralFieldsProps = Omit<PromiseEditorProps, "disabled"> & {
  option: PromiseOption;
  disabled: boolean;
  /** As medidas de gasto no lugar dos impostos gerais */
  spending: boolean;
};

/** O nome da medida no seletor: o imposto com o valor de hoje ou a medida de gasto com o dela. */
function optionLabel(candidate: PromiseOption) {
  return isSpending(candidate.kind)
    ? `${SPENDING_LABEL[candidate.kind]} · hoje ${spendingValue(candidate.kind, candidate.baseline)}`
    : isGeneral(candidate.kind)
      ? generalLabel(candidate.kind, candidate.baseline)
      : candidate.kind;
}

function GeneralFields({ spending, draft, option, panel, taken, disabled, onChange }: GeneralFieldsProps) {
  const kinds = panel.options.filter((candidate) => isSpending(candidate.kind) === spending);
  const price = isGeneral(draft.kind) ? TAX_PRICE[draft.kind] : undefined;
  const summary = isGeneral(draft.kind) ? TAX_SUMMARY[draft.kind] : undefined;

  return (
    <div className="grid gap-3.5 sm:grid-cols-[minmax(0,1fr)_minmax(0,1.3fr)]">
      <Field data-guided-target="promise-kind" data-guided-value={draft.kind}>
        <div className="flex items-center gap-1.5">
          <FieldLabel>Medida</FieldLabel>
          {price && <TaxPriceHint label={optionLabel(option)} price={price} />}
        </div>
        <OptionSelect
          value={draft.kind}
          disabled={disabled}
          options={kinds.map((candidate) => {
            const promised = taken.has(candidate.kind) && candidate.kind !== draft.kind;
            return {
              value: candidate.kind,
              label: optionLabel(candidate),
              disabled: promised,
              reason: promised ? "já prometida" : undefined,
            };
          })}
          onChange={(value) => {
            const next = kinds.find((candidate) => candidate.kind === value);
            if (next) onChange({ kind: next.kind, target: next.baseline, sector: null, segment: null });
          }}
          aria-label="Medida"
          className="w-full"
        />
        <FieldDescription>
          {summary ?? "Uma medida que o governo pode propor, com o alvo que a chapa promete."}
        </FieldDescription>
      </Field>

      {/* O controle remonta ao trocar de medida: o texto digitado nasce do alvo dela */}
      <TargetField key={draft.kind} draft={draft} option={option} disabled={disabled} onChange={onChange} />
    </div>
  );
}

type TargetFieldProps = {
  draft: PromiseDraft;
  option: PromiseOption;
  disabled: boolean;
  onChange: (draft: PromiseDraft) => void;
};

const percentText = (fraction: string | null) =>
  fraction === null ? "" : String(Math.round(Number(fraction) * 1000) / 10).replace(".", ",");

function TargetField({ draft, option, disabled, onChange }: TargetFieldProps) {
  const isMoney = option.kind === "STOCK_EXEMPTION";
  const [text, setText] = useState(() =>
    isMoney ? formatMoney(String(Math.round(Number(draft.target ?? 0) * 100))) : percentText(draft.target),
  );

  const set = (target: string | null) => onChange({ ...draft, target });

  if (isMoney) {
    return (
      <Field>
        <FieldLabel htmlFor="promise-limit">Novo limite por mês</FieldLabel>
        <Input
          id="promise-limit"
          numeric
          inputMode="decimal"
          placeholder="R$ 0,00"
          disabled={disabled}
          value={text}
          onChange={(event) => {
            const next = formatMoney(event.target.value);
            setText(next);
            const value = normalizeNumberString(next);
            set(value === "" ? null : value);
          }}
        />
        <FieldDescription>Hoje a isenção vai {`até ${displayMoneyCompact(option.baseline)}/mês`}.</FieldDescription>
      </Field>
    );
  }

  const limit = Number(option.limit ?? 1) * 100;
  // O auxílio e as obras andam em décimos de ponto; os reajustes, em meios pontos
  const sliderStep = isSpending(option.kind) && !isRaise(option.kind) ? SPENDING_SLIDER_STEP : RATE_SLIDER_STEP;
  const floor = Number(option.floor) * 100;
  const sliderValue = Math.min(Math.max(Number(draft.target ?? option.baseline) * 100, floor), limit);

  return (
    <Field>
      <div className="flex items-center justify-between">
        <FieldLabel htmlFor="promise-target">Alvo (%)</FieldLabel>
        <span className="text-xs text-muted-foreground">passo de {Number(option.step) * 100} pontos</span>
      </div>
      <div className="grid grid-cols-[minmax(0,1fr)_84px] items-center gap-3.5">
        <Slider
          aria-label="Alvo da promessa"
          min={floor}
          max={limit}
          step={sliderStep}
          disabled={disabled}
          value={sliderValue}
          onValueChange={(next) => {
            const fraction = String(Math.round(next * 10) / 1000);
            setText(percentText(fraction));
            set(fraction);
          }}
        />
        <Input
          id="promise-target"
          data-guided-target="promise-target"
          numeric
          inputMode="decimal"
          disabled={disabled}
          value={text}
          onChange={(event) => {
            setText(event.target.value);
            set(rateToFraction(event.target.value));
          }}
        />
      </div>
      <FieldDescription>
        Hoje {isSpending(option.kind) ? spendingValue(option.kind, option.baseline) : percentLabel(option.baseline)}.
        Quanto maior o passo, mais rende agora e mais rejeição soma se não cumprir.
      </FieldDescription>
    </Field>
  );
}

type SectorFieldsProps = Omit<PromiseEditorProps, "taken">;

function SectorFields({ draft, panel, disabled, onChange }: SectorFieldsProps) {
  const sector = panel.sectors.find((candidate) => candidate.name === draft.sector);
  const segment = sector?.segments.find((candidate) => candidate.name === draft.segment);

  return (
    <div className="grid gap-3.5">
      <Field>
        <FieldLabel>Setor</FieldLabel>
        <OptionSelect
          value={draft.sector ?? null}
          disabled={disabled}
          options={panel.sectors.map((candidate) => ({
            value: candidate.name,
            label: `${candidate.name} · ${candidate.assets} ativos`,
            triggerLabel: candidate.name,
          }))}
          onChange={(value) => onChange({ ...draft, sector: value, segment: null })}
          aria-label="Setor"
          className="w-full"
        />
        {sector && <FieldDescription>{displayList(sector.tickers)}.</FieldDescription>}
      </Field>

      {sector && sector.segments.length > 1 && (
        <Field>
          <FieldLabel>Segmento</FieldLabel>
          <OptionSelect
            value={draft.segment ?? WHOLE_SECTOR}
            disabled={disabled}
            options={[
              {
                value: WHOLE_SECTOR,
                label: `O setor inteiro · ${sector.assets} ativos`,
                triggerLabel: "O setor inteiro",
              },
              ...sector.segments.map((candidate) => ({
                value: candidate.name,
                label: `${candidate.name} · ${candidate.assets} ativos`,
                triggerLabel: candidate.name,
              })),
            ]}
            onChange={(value) => onChange({ ...draft, segment: value === WHOLE_SECTOR ? null : value })}
            aria-label="Segmento"
            className="w-full"
          />
          {segment && (
            <FieldDescription>Só os {segment.assets} ativos desse segmento entram na promessa.</FieldDescription>
          )}
        </Field>
      )}
      <p className="text-xs text-muted-foreground">
        A promessa de setor é sim ou não: cumprida quando o setor passa a ser isento.
      </p>
    </div>
  );
}
