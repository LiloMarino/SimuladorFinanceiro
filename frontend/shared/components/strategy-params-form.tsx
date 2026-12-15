import type { ReactNode } from "react";
import { Plus, Trash2 } from "lucide-react";
import { Button } from "@/shared/components/ui/button";
import { InfoHint } from "@/shared/components/info-hint";
import { OptionSelect } from "@/shared/components/option-select";
import {
  Field,
  FieldContent,
  FieldDescription,
  FieldError,
  FieldLabel,
  FieldSet,
  FieldTitle,
} from "@/shared/components/ui/field";
import { InputGroup, InputGroupAddon, InputGroupInput } from "@/shared/components/ui/input-group";
import { RadioGroup, RadioGroupItem } from "@/shared/components/ui/radio-group";
import { Switch } from "@/shared/components/ui/switch";
import { cashShare } from "@/shared/lib/strategy-orders";
import { displayMoney } from "@/shared/lib/utils/display";
import type { BotTicker, StrategyInfo, StrategyParam } from "@/types";
import {
  boundText,
  draftTargets,
  draftTickers,
  hiddenByChoice,
  integerDraft,
  kindOf,
  MONEY_UNIT,
  rangeHint,
  paramText,
  targetsTotal,
  tickerList,
  tickerOption,
  type ParamDraft,
  type ParamValues,
  type TargetDraft,
  type TargetKind,
} from "@/shared/lib/strategy-params";
import { TickerPicker } from "@/shared/components/ticker-picker";

type StrategyParamsFormProps = {
  strategy: StrategyInfo;
  draft: ParamDraft;
  /** O que está salvo (ou o padrão, se a estratégia está desligada) */
  saved: ParamValues;
  /** Erro por campo: o que o servidor devolveu e o que a digitação ainda não permite */
  errors: Record<string, string>;
  tickerOptions: BotTicker[];
  /** Ações da carteira; fora da partida não há carteira e o atalho "Só as da carteira" fica desligado */
  heldTickers?: string[] | undefined;
  /** Caixa de hoje, em reais */
  cash: string;
  /** De onde vem o caixa do exemplo: "o caixa de hoje" ou "o saldo inicial" */
  cashLabel?: string;
  /** Ação ao lado do título, como "Restaurar padrão" */
  headerAction?: ReactNode;
  /** Compara cada número com o padrão da estratégia: o que mudou fica em azul, com o aviso "Mudou" */
  compareToDefault?: boolean | undefined;
  onChange: (draft: ParamDraft) => void;
};

/** Os parâmetros da estratégia: números com unidade, o ativo, a lista de ações, a lista de alvos e o exemplo em reais. */
export function StrategyParamsForm({
  strategy,
  draft,
  saved,
  errors,
  tickerOptions,
  heldTickers,
  cash,
  cashLabel = "o caixa de hoje",
  headerAction,
  compareToDefault = false,
  onChange,
}: StrategyParamsFormProps) {
  const percentParam = strategy.params.find((param) => param.kind === "percent");
  const percentText = percentParam ? draft[percentParam.key] : undefined;
  const percent = typeof percentText === "string" && percentText !== "" ? Number(percentText) : NaN;

  return (
    <div className="grid gap-3.5">
      <div className="flex items-baseline justify-between">
        <span className="text-xs font-semibold tracking-[.06em] text-faint-foreground uppercase">Parâmetros</span>
        {headerAction}
      </div>
      <div className="grid gap-4 sm:grid-cols-2">
        {strategy.params.map((param) => {
          if (hiddenByChoice(param, draft)) return null;
          switch (param.kind) {
            case "tickers":
              return (
                <TickersField
                  key={param.key}
                  param={param}
                  tickers={draftTickers(draft[param.key])}
                  error={errors[param.key]}
                  options={tickerOptions}
                  held={heldTickers}
                  onChange={(tickers) => onChange({ ...draft, [param.key]: tickers })}
                />
              );
            case "targets":
              return (
                <TargetsField
                  key={param.key}
                  param={param}
                  rows={draftTargets(draft[param.key])}
                  error={errors[param.key]}
                  options={tickerOptions}
                  onChange={(rows) => onChange({ ...draft, [param.key]: rows })}
                />
              );
            case "ticker":
              return (
                <AssetField
                  key={param.key}
                  param={param}
                  ticker={paramText(draft[param.key])}
                  error={errors[param.key]}
                  options={tickerOptions}
                  onChange={(ticker) => onChange({ ...draft, [param.key]: ticker })}
                />
              );
            case "choice":
              return (
                <ChoiceField
                  key={param.key}
                  param={param}
                  value={paramText(draft[param.key])}
                  onChange={(value) => onChange({ ...draft, [param.key]: value })}
                />
              );
            case "boolean":
              return (
                <BooleanField
                  key={param.key}
                  param={param}
                  checked={draft[param.key] === true}
                  onChange={(checked) => onChange({ ...draft, [param.key]: checked })}
                />
              );
            case "int":
            case "percent":
              return (
                <NumberField
                  key={param.key}
                  param={param}
                  disabled={param.enabled_by != null && draft[param.enabled_by] !== true}
                  text={paramText(draft[param.key])}
                  saved={saved[param.key]}
                  compareToDefault={compareToDefault}
                  error={errors[param.key]}
                  onChange={(text) => onChange({ ...draft, [param.key]: text })}
                />
              );
            default:
              return param.kind satisfies never;
          }
        })}
      </div>

      {Number.isFinite(percent) && (
        <p className="rounded-lg bg-subtle px-2.5 py-2 text-xs leading-relaxed text-muted-foreground">
          Com {cashLabel}, cada compra usa até{" "}
          <b className="font-mono text-foreground">{displayMoney(cashShare(cash, percent))}</b> ({percent}% de{" "}
          <span className="font-mono">{displayMoney(cash)}</span>).
        </p>
      )}
    </div>
  );
}

type NumberFieldProps = {
  param: StrategyParam;
  /** O campo vale só com a chave de `enabled_by` ligada */
  disabled: boolean;
  text: string;
  saved: ParamValues[string] | undefined;
  compareToDefault: boolean;
  error: string | undefined;
  onChange: (text: string) => void;
};

function NumberField({ param, disabled, text, saved, compareToDefault, error, onChange }: NumberFieldProps) {
  const savedNumber = typeof saved === "number" ? saved : null;
  const bound = (value: number | null) => (value === null ? "" : boundText(param.unit, value));
  const changed = compareToDefault && text.trim() !== paramText(param.default);
  const description =
    !compareToDefault && savedNumber !== null && text.trim() !== String(savedNumber)
      ? `Era ${boundText(param.unit, savedNumber)} · de ${bound(param.min)} a ${bound(param.max)}`
      : rangeHint(param);
  const id = `strategy-param-${param.key}`;

  return (
    <Field data-invalid={!!error}>
      <div className="flex items-center gap-1.5">
        <FieldLabel htmlFor={id}>{param.label}</FieldLabel>
        <InfoHint label={`Como ${param.label} muda a estratégia`}>{param.hint}</InfoHint>
      </div>
      <InputGroup size="lg" tone={changed ? "changed" : "default"}>
        <InputGroupInput
          id={id}
          numeric
          inputMode={(param.min ?? 0) < 0 ? "text" : "numeric"}
          value={text}
          disabled={disabled}
          aria-invalid={!!error}
          onChange={(event) => onChange(integerDraft(event.target.value, param))}
        />
        {param.unit && (
          <InputGroupAddon align={param.unit === MONEY_UNIT ? "inline-start" : "inline-end"}>
            {param.unit}
          </InputGroupAddon>
        )}
      </InputGroup>
      {error && <FieldError>{error}</FieldError>}
      <FieldDescription>
        {description}
        {changed && (
          <>
            {" · "}
            <b className="font-semibold text-info">Mudou</b>
          </>
        )}
      </FieldDescription>
    </Field>
  );
}

type BooleanFieldProps = {
  param: StrategyParam;
  checked: boolean;
  onChange: (checked: boolean) => void;
};

function BooleanField({ param, checked, onChange }: BooleanFieldProps) {
  const id = `strategy-param-${param.key}`;

  return (
    <Field orientation="horizontal" className="items-center sm:col-span-2">
      <Switch id={id} checked={checked} onCheckedChange={onChange} />
      <FieldContent>
        <div className="flex items-center gap-1.5">
          <FieldLabel htmlFor={id}>{param.label}</FieldLabel>
          <InfoHint label={`Como ${param.label} muda a estratégia`}>{param.hint}</InfoHint>
        </div>
      </FieldContent>
    </Field>
  );
}

type ChoiceFieldProps = {
  param: StrategyParam;
  value: string;
  onChange: (value: string) => void;
};

function ChoiceField({ param, value, onChange }: ChoiceFieldProps) {
  return (
    <FieldSet className="sm:col-span-2">
      <FieldTitle>{param.label}</FieldTitle>
      <RadioGroup value={value} onValueChange={onChange} dense>
        {(param.options ?? []).map((option) => {
          const id = `strategy-param-${param.key}-${option.value}`;
          return (
            <Field key={option.value} orientation="horizontal" className="items-start">
              <RadioGroupItem value={option.value} id={id} className="mt-0.5" />
              <FieldContent>
                <div className="flex items-center gap-1.5">
                  <FieldLabel htmlFor={id}>{option.label}</FieldLabel>
                  <InfoHint label={`Como a regra ${option.label} escolhe`}>{option.hint}</InfoHint>
                </div>
                <FieldDescription>{option.summary}</FieldDescription>
              </FieldContent>
            </Field>
          );
        })}
      </RadioGroup>
    </FieldSet>
  );
}

type AssetFieldProps = {
  param: StrategyParam;
  ticker: string;
  error: string | undefined;
  options: BotTicker[];
  onChange: (ticker: string) => void;
};

function AssetField({ param, ticker, error, options, onChange }: AssetFieldProps) {
  const id = `strategy-param-${param.key}`;

  return (
    <Field data-invalid={!!error}>
      <div className="flex items-center gap-1.5">
        <FieldLabel htmlFor={id}>{param.label}</FieldLabel>
        <InfoHint label={`Como ${param.label} muda a estratégia`}>{param.hint}</InfoHint>
      </div>
      <OptionSelect
        id={id}
        options={options.map(tickerOption)}
        value={ticker === "" ? null : ticker}
        onChange={onChange}
        placeholder="Escolha uma ação"
        searchPlaceholder="Buscar ação por código ou nome"
        emptyText="Nenhuma ação encontrada."
        invalid={!!error}
        className="w-full"
      />
      {error && <FieldError>{error}</FieldError>}
      <FieldDescription>{rangeHint(param)}</FieldDescription>
    </Field>
  );
}

type TickersFieldProps = {
  param: StrategyParam;
  tickers: string[];
  error: string | undefined;
  options: BotTicker[];
  held: string[] | undefined;
  onChange: (tickers: string[]) => void;
};

function TickersField({ param, tickers, error, options, held, onChange }: TickersFieldProps) {
  const id = `strategy-param-${param.key}`;
  const standard = tickerList(param.default);

  return (
    <Field data-invalid={!!error}>
      <div className="flex items-center gap-1.5">
        <FieldLabel htmlFor={id}>{param.label}</FieldLabel>
        <InfoHint label={`Como ${param.label} muda a estratégia`}>{param.hint}</InfoHint>
      </div>
      <TickerPicker
        id={id}
        options={options}
        selected={tickers}
        standard={standard}
        max={param.max ?? null}
        held={held}
        invalid={!!error}
        onChange={onChange}
      />
      {error && <FieldError>{error}</FieldError>}
      <FieldDescription>
        {options.length === 0
          ? "O host importa ações na Central de dados."
          : `Padrão: as ${standard.length} ações mais negociadas.`}
      </FieldDescription>
    </Field>
  );
}

type TargetsFieldProps = {
  param: StrategyParam;
  rows: TargetDraft[];
  error: string | undefined;
  options: BotTicker[];
  onChange: (rows: TargetDraft[]) => void;
};

function TargetsField({ param, rows, error, options, onChange }: TargetsFieldProps) {
  const id = `strategy-param-${param.key}`;
  const total = targetsTotal(rows);
  const used = new Set(rows.map((row) => row.ticker));
  const free = options.filter((option) => !used.has(option.ticker));
  const kinds = param.options ?? [];
  const usedKinds = new Set<string>(rows.map(kindOf));
  const nextKind = kinds.find((option) => (option.value === "stock" ? free.length > 0 : !usedKinds.has(option.value)));
  const nameOf = (row: TargetDraft) =>
    row.ticker || kinds.find((option) => option.value === kindOf(row))?.label || "o alvo";

  const update = (index: number, patch: Partial<TargetDraft>) =>
    onChange(rows.map((row, position) => (position === index ? { ...row, ...patch } : row)));
  const changeKind = (index: number, kind: string) =>
    onChange(
      rows.map((row, position) =>
        position === index ? newRow(param, kind, free[0]?.ticker ?? "", row.target_pct) : row,
      ),
    );
  const add = () => {
    if (!nextKind) return;
    const target_pct = String(Math.max(1, Math.min(10, 100 - total)));
    onChange([...rows, newRow(param, nextKind.value, free[0]?.ticker ?? "", target_pct)]);
  };

  return (
    <Field data-invalid={!!error} className="sm:col-span-2">
      <div className="flex items-center gap-1.5">
        <FieldLabel htmlFor={`${id}-0`}>{param.label}</FieldLabel>
        <InfoHint label={`Como ${param.label} muda a estratégia`}>{param.hint}</InfoHint>
      </div>
      <div className="grid gap-2">
        {rows.map((row, index) => {
          const kind = kindOf(row);
          const current = kinds.find((option) => option.value === kind);
          return (
            <div key={index} className="flex flex-wrap items-center gap-2">
              <div className="flex w-56 max-w-full items-center gap-1">
                <OptionSelect
                  id={`${id}-${index}`}
                  options={kinds.map((option) => ({
                    value: option.value,
                    label: option.label,
                    description: option.summary,
                    disabled:
                      option.value === "stock"
                        ? free.length === 0 && kind !== "stock"
                        : usedKinds.has(option.value) && option.value !== kind,
                    reason: option.value === "stock" ? "Todas as ações já estão nas metas." : "Já está nas metas.",
                  }))}
                  value={kind}
                  onChange={(value) => changeKind(index, value)}
                  search={false}
                  invalid={!!error}
                  aria-label={`Tipo do alvo ${index + 1}`}
                  className="w-full"
                />
                {current && <InfoHint label={`Como funciona ${current.label}`}>{current.hint}</InfoHint>}
              </div>
              {kind === "stock" && (
                <OptionSelect
                  options={options
                    .filter((option) => option.ticker === row.ticker || !used.has(option.ticker))
                    .map(tickerOption)}
                  value={row.ticker || null}
                  onChange={(ticker) => update(index, { ticker })}
                  placeholder="Escolha uma ação"
                  searchPlaceholder="Buscar ação por código ou nome"
                  emptyText="Nenhuma ação encontrada."
                  aria-label={`Ação do alvo ${index + 1}`}
                  invalid={!!error}
                  className="min-w-48 flex-1"
                />
              )}
              {kind === "rule_stocks" && (
                <>
                  <OptionSelect
                    options={(param.rule_param?.options ?? []).map((option) => ({
                      value: option.value,
                      label: option.label,
                      description: option.summary,
                    }))}
                    value={row.rule ?? null}
                    onChange={(rule) => update(index, { rule })}
                    search={false}
                    aria-label={`Regra do alvo ${index + 1}`}
                    invalid={!!error}
                    className="min-w-48 flex-1"
                  />
                  <InputGroup size="lg" className="w-28">
                    <InputGroupInput
                      numeric
                      inputMode="numeric"
                      value={row.count ?? ""}
                      aria-label={`Quantas ações pela regra no alvo ${index + 1}`}
                      aria-invalid={!!error}
                      onChange={(event) => update(index, { count: event.target.value.replace(/\D/g, "") })}
                    />
                    <InputGroupAddon align="inline-end">ações</InputGroupAddon>
                  </InputGroup>
                </>
              )}
              {kind !== "stock" && kind !== "rule_stocks" && (
                <span className="min-w-48 flex-1 text-xs text-muted-foreground">{current?.summary}</span>
              )}
              <InputGroup size="lg" className="w-30">
                <InputGroupInput
                  numeric
                  inputMode="numeric"
                  value={row.target_pct}
                  aria-label={`Meta de ${nameOf(row)}`}
                  aria-invalid={!!error}
                  onChange={(event) => update(index, { target_pct: event.target.value.replace(/\D/g, "") })}
                />
                <InputGroupAddon align="inline-end">%</InputGroupAddon>
              </InputGroup>
              <Button
                type="button"
                variant="ghost"
                size="icon-sm"
                aria-label={`Remover ${nameOf(row)}`}
                disabled={rows.length === 1}
                onClick={() => onChange(rows.filter((_, position) => position !== index))}
              >
                <Trash2 />
              </Button>
            </div>
          );
        })}
        <Button type="button" variant="outline" size="sm" disabled={!nextKind} onClick={add}>
          <Plus />
          Adicionar alvo
        </Button>
      </div>
      {error && <FieldError>{error}</FieldError>}
      <FieldDescription>
        Metas somam <b className="font-mono font-semibold text-foreground">{total}%</b> · Renda fixa fica com{" "}
        <b className="font-mono font-semibold text-foreground">{Math.max(0, 100 - total)}%</b>
      </FieldDescription>
    </Field>
  );
}

/** Uma linha nova do tipo escolhido; a ação nasce com a primeira livre e a regra com o padrão da API. */
function newRow(param: StrategyParam, kind: string, ticker: string, target_pct: string): TargetDraft {
  if (kind === "stock") return { ticker, target_pct };
  if (kind === "rule_stocks")
    return {
      kind,
      rule: paramText(param.rule_param?.default),
      count: paramText(param.count_param?.default),
      target_pct,
    };
  return { kind: kind as TargetKind, target_pct };
}
