import type { SelectOption } from "@/shared/components/option-select";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import type { AssetTarget, BotTicker, StrategyInfo, StrategyParam, StrategyParamValue } from "@/types";

export type ParamValues = Record<string, StrategyParamValue>;

/** A ação como opção de seletor: a busca olha o código e o nome da empresa. */
export const tickerOption = (option: BotTicker): SelectOption => ({
  value: option.ticker,
  label: option.ticker,
  description: option.name,
  searchText: `${option.ticker} ${option.name}`,
});

/** As ações do conjunto na ordem das opções, que é a ordem em que a escolha é guardada. */
export function inOptionOrder(options: readonly BotTicker[], tickers: readonly string[]) {
  const wanted = new Set(tickers);
  return options.map((option) => option.ticker).filter((ticker) => wanted.has(ticker));
}

/** Duas escolhas de ações são a mesma quando têm as mesmas ações, em qualquer ordem. */
export function sameTickerSet(a: readonly string[], b: readonly string[]) {
  const right = new Set(b);
  return a.length === right.size && a.every((ticker) => right.has(ticker));
}
/** O tipo de um alvo: ação, ações pela regra, Tesouro, conta em dólar ou CDI de liquidez diária. */
export type TargetKind = NonNullable<AssetTarget["kind"]>;

/** Como cada tipo de alvo aparece nas etiquetas. */
const TARGET_KIND_LABELS: Record<TargetKind, string> = {
  stock: "Ação",
  daily_cdi: "CDI de liquidez diária",
  treasury_selic: "Tesouro Selic",
  treasury_prefixed: "Tesouro prefixado",
  treasury_ipca: "Tesouro IPCA+",
  dollar_account: "Conta em dólar",
  rule_stocks: "Ações pela regra",
};

/** O tipo da linha; alvo gravado sem tipo é uma ação. */
export const kindOf = (target: Pick<AssetTarget, "kind">): TargetKind => target.kind ?? "stock";

/** Uma linha da lista de alvos enquanto o jogador digita: meta e quantidade são texto até virarem número. */
export type TargetDraft = Omit<AssetTarget, "target_pct" | "count"> & { target_pct: string; count?: string };

/** Um item de lista de parâmetros: a ação sozinha (lista de ações) ou a ação com a meta (alvos). */
const isAssetTarget = (item: string | AssetTarget): item is AssetTarget => typeof item !== "string";

/** A lista de ações de um parâmetro `tickers`; os itens de outro tipo ficam de fora. */
export const tickerList = (value: StrategyParamValue | undefined): string[] =>
  Array.isArray(value) ? value.filter((item): item is string => typeof item === "string") : [];

/** A lista de alvos de um parâmetro `targets`; os itens de outro tipo ficam de fora. */
export const targetList = (value: StrategyParamValue | undefined): AssetTarget[] =>
  Array.isArray(value) ? value.filter(isAssetTarget) : [];

/** O que o jogador digitou: texto nos campos numéricos e no ativo, lista nas ações e nos alvos, ligado/desligado nas chaves. */
export type ParamDraft = Record<string, string | string[] | TargetDraft[] | boolean>;

/** As ações de um parâmetro `tickers` no rascunho; vazio quando o campo não é uma lista de ações. */
export const draftTickers = (entry: ParamDraft[string] | undefined): string[] =>
  Array.isArray(entry) ? entry.filter((item) => typeof item === "string") : [];

/** As linhas de um parâmetro `targets` no rascunho; vazio quando o campo não é uma lista de alvos. */
export const draftTargets = (entry: ParamDraft[string] | undefined): TargetDraft[] =>
  Array.isArray(entry) ? entry.filter((item) => typeof item !== "string") : [];

/** A soma das metas digitadas, em %; linhas com meta que ainda não é número valem zero. */
export const targetsTotal = (rows: readonly TargetDraft[]) =>
  rows.reduce((sum, row) => sum + (/^\d+$/.test(row.target_pct.trim()) ? Number(row.target_pct) : 0), 0);

/** A opção de regra que deixa a lista de ações por conta do jogador: os parâmetros dela só valem nesta opção. */
const OWN_LIST_RULE = "custom";

/** O parâmetro depende de uma escolha (`choice`) e a escolha atual não o libera: ele some do formulário. */
export function hiddenByChoice(param: StrategyParam, entries: Record<string, unknown>) {
  if (param.enabled_by == null || param.enabled_when == null) return false;
  const choice = entries[param.enabled_by];
  return typeof choice !== "string" || !param.enabled_when.includes(choice);
}

/** O parâmetro depende de uma chave (`boolean`) desligada: o campo aparece e fica travado. A escolha (`choice`) controla só a visibilidade. */
export function disabledByKey(param: StrategyParam, entries: Record<string, unknown>) {
  return param.enabled_by != null && param.enabled_when == null && entries[param.enabled_by] !== true;
}

export function defaultValues(strategy: StrategyInfo): ParamValues {
  return Object.fromEntries(strategy.params.map((param) => [param.key, param.default]));
}

/**
 * Os valores com que o formulário nasce: os salvos no perfil, e o padrão onde não há nada salvo.
 * As ações salvas que a partida não tem saem da lista e voltam em `missing`, para o aviso.
 */
export function profileValues(strategy: StrategyInfo, saved: ParamValues | undefined, options: readonly BotTicker[]) {
  const known = new Set(options.map((option) => option.ticker));
  const values = defaultValues(strategy);
  const missing: string[] = [];
  for (const param of strategy.params) {
    const value = saved?.[param.key];
    if (value === undefined) continue;
    if (param.kind === "targets") {
      const targets = targetList(value);
      const absent = (target: AssetTarget) => kindOf(target) === "stock" && !known.has(target.ticker ?? "");
      const kept = targets.filter((target) => !absent(target));
      missing.push(...targets.filter(absent).map((target) => target.ticker ?? ""));
      if (kept.length > 0) values[param.key] = kept;
    } else if (Array.isArray(value)) {
      const tickers = tickerList(value);
      const kept = tickers.filter((ticker) => known.has(ticker));
      missing.push(...tickers.filter((ticker) => !known.has(ticker)));
      if (kept.length > 0) values[param.key] = kept;
    } else if (param.kind === "ticker" && typeof value === "string") {
      if (known.has(value)) values[param.key] = value;
      else missing.push(value);
    } else {
      values[param.key] = value;
    }
  }
  // Parâmetros salvos só com a lista de ações (sem regra) abrem como Lista própria, com as mesmas ações
  for (const choice of strategy.params.filter((param) => param.kind === "choice")) {
    const ownParams = strategy.params.filter(
      (param) => param.enabled_by === choice.key && param.enabled_when?.join() === OWN_LIST_RULE,
    );
    if (saved?.[choice.key] === undefined && ownParams.some((param) => saved?.[param.key] !== undefined))
      values[choice.key] = OWN_LIST_RULE;
  }
  return { values, missing };
}

function toTargetDraft({ target_pct, count, ...rest }: AssetTarget): TargetDraft {
  return count === undefined
    ? { ...rest, target_pct: String(target_pct) }
    : { ...rest, target_pct: String(target_pct), count: String(count) };
}

export function toDraft(values: ParamValues): ParamDraft {
  return Object.fromEntries(
    Object.entries(values).map(([key, value]): [string, ParamDraft[string]] => {
      if (typeof value === "number") return [key, String(value)];
      if (Array.isArray(value) && value.some(isAssetTarget)) return [key, targetList(value).map(toTargetDraft)];
      return [key, Array.isArray(value) ? tickerList(value) : value];
    }),
  );
}

/** O rascunho de uma estratégia nos valores padrão dela. */
export const defaultDraft = (strategy: StrategyInfo) => toDraft(defaultValues(strategy));

/** O alvo pronto para o servidor; nulo enquanto falta a ação, a regra, a quantidade ou a meta não é inteira. */
function targetValue(row: TargetDraft): AssetTarget | null {
  if (!/^\d+$/.test(row.target_pct.trim())) return null;
  const target_pct = Number(row.target_pct);
  const kind = kindOf(row);
  if (kind === "stock") return row.ticker ? { ticker: row.ticker, target_pct } : null;
  if (kind !== "rule_stocks") return { kind, target_pct };
  const count = row.count?.trim() ?? "";
  if (!row.rule || !/^\d+$/.test(count)) return null;
  return { kind, rule: row.rule, count: Number(count), target_pct };
}

/** Valores prontos para o servidor; nulo enquanto algum campo numérico não é um inteiro ou falta o ativo. */
export function fromDraft(params: StrategyParam[], draft: ParamDraft): ParamValues | null {
  const values: ParamValues = {};
  for (const param of params) {
    const entry = draft[param.key];
    if (param.kind === "tickers") {
      values[param.key] = draftTickers(entry);
      continue;
    }
    if (param.kind === "targets") {
      const rows = draftTargets(entry);
      const targets = rows.map(targetValue);
      if (targets.some((target) => target === null)) return null;
      values[param.key] = targets.filter((target) => target !== null);
      continue;
    }
    if (param.kind === "ticker") {
      if (typeof entry !== "string" || entry === "") return null;
      values[param.key] = entry;
      continue;
    }
    if (param.kind === "boolean") {
      values[param.key] = entry === true;
      continue;
    }
    if (param.kind === "choice") {
      if (typeof entry !== "string" || entry === "") return null;
      values[param.key] = entry;
      continue;
    }
    if (typeof entry !== "string" || !INTEGER_TEXT.test(entry.trim())) return null;
    values[param.key] = Number(entry);
  }
  return values;
}

/** Número inteiro digitado, com o sinal de menos para os parâmetros que aceitam valor negativo. */
const INTEGER_TEXT = /^-?\d+$/;

/** O texto do campo inteiro só com dígitos; o menos entra só no começo e só quando a faixa do parâmetro vai abaixo de zero. */
export function integerDraft(text: string, param: Pick<StrategyParam, "min">) {
  const digits = text.replace(/\D/g, "");
  return (param.min ?? 0) < 0 && text.trimStart().startsWith("-") ? `-${digits}` : digits;
}

/** O JSON com as chaves de cada objeto em ordem: o alvo vale o mesmo seja qual for a ordem em que o servidor ou o formulário escreveu os campos. */
const canonical = (value: unknown) =>
  JSON.stringify(value, (_key, item: unknown) =>
    item !== null && typeof item === "object" && !Array.isArray(item)
      ? Object.fromEntries(Object.entries(item).sort(([a], [b]) => a.localeCompare(b)))
      : item,
  );

/** Duas listas de parâmetro são iguais na ordem e no conteúdo, seja de ações ou de alvos. */
const sameList = (a: readonly unknown[], b: readonly unknown[]) => canonical(a) === canonical(b);

export function sameValues(a: ParamValues, b: ParamValues) {
  const keys = Object.keys(a);
  return (
    keys.length === Object.keys(b).length &&
    keys.every((key) => {
      const left = a[key];
      const right = b[key];
      return Array.isArray(left) && Array.isArray(right) ? sameList(left, right) : left === right;
    })
  );
}

/** O valor de um parâmetro escalar como texto; listas e alvos não têm texto único. */
export const paramText = (value: StrategyParamValue | ParamDraft[string] | undefined) =>
  typeof value === "string" || typeof value === "number" ? String(value) : "";

/** A unidade em reais: o campo a mostra como prefixo e os textos escrevem o número como dinheiro. */
export const MONEY_UNIT = "R$";

/** O número de um parâmetro como o texto de apoio o lê: "5%" e "R$ 1.000" levam a unidade; as outras ficam no campo. */
export function boundText(unit: StrategyParam["unit"], value: number) {
  if (unit === "%") return `${value}%`;
  if (unit === MONEY_UNIT) return displayMoneyWhole(value);
  return String(value);
}

/** O número de um parâmetro com a unidade por extenso ("20 dias", "30%", "R$ 1.000"), como as etiquetas o leem. */
function unitText(unit: StrategyParam["unit"], value: number) {
  return unit && unit !== "%" && unit !== MONEY_UNIT ? `${value} ${unit}` : boundText(unit, value);
}

/** Texto de apoio sob o campo: o padrão e a faixa que vale ("Padrão 50 · de 5 a 100"). */
export function rangeHint(param: StrategyParam) {
  if (param.kind === "tickers" || param.kind === "targets" || param.kind === "boolean" || param.kind === "choice")
    return null;
  if (param.kind === "ticker") return `Padrão ${paramText(param.default)}`;
  const bound = (value: StrategyParamValue | null) =>
    typeof value === "number" ? boundText(param.unit, value) : paramText(value ?? undefined);
  return `Padrão ${bound(param.default)} · de ${bound(param.min)} a ${bound(param.max)}`;
}

/** O que a digitação ainda não permite, por campo: lista vazia, ativo faltando, não inteiro ou fora da faixa. */
export function draftErrors(params: StrategyParam[], draft: ParamDraft) {
  const errors: Record<string, string> = {};
  for (const param of params) {
    if (hiddenByChoice(param, draft)) continue;
    const entry = draft[param.key];
    if (param.kind === "tickers" && Array.isArray(entry) && entry.length === 0)
      errors[param.key] = "Escolha ao menos uma ação.";
    if (param.kind === "ticker" && entry === "") errors[param.key] = "Escolha uma ação.";
    if (param.kind === "targets" && Array.isArray(entry)) {
      const message = targetsError(param, draftTargets(entry));
      if (message) errors[param.key] = message;
    }
    if ((param.kind === "int" || param.kind === "percent") && typeof entry === "string") {
      if (!INTEGER_TEXT.test(entry.trim())) errors[param.key] = "Digite um número inteiro.";
      else if (param.min != null && param.max != null && (Number(entry) < param.min || Number(entry) > param.max)) {
        errors[param.key] = `Use de ${boundText(param.unit, param.min)} a ${boundText(param.unit, param.max)}.`;
      }
    }
  }
  return errors;
}

/** O primeiro problema da lista de alvos digitada: vazia, repetida, meta ou quantidade fora da faixa, soma acima de 100%. */
function targetsError(param: StrategyParam, rows: readonly TargetDraft[]) {
  const min = param.min ?? 1;
  const max = param.max ?? 100;
  if (rows.length === 0) return "Escolha ao menos um alvo.";
  const stocks = rows.filter((row) => kindOf(row) === "stock").map((row) => row.ticker);
  if (new Set(stocks).size !== stocks.length) return "Cada ação aparece uma vez só.";
  const others = rows.map(kindOf).filter((kind) => kind !== "stock");
  if (new Set(others).size !== others.length) return "Cada tipo de alvo aparece uma vez só, menos as ações.";
  const invalid = rows.some((row) => {
    const text = row.target_pct.trim();
    return !/^\d+$/.test(text) || Number(text) < min || Number(text) > max;
  });
  if (invalid) return `Use metas de ${min}% a ${max}%.`;
  const count = param.count_param;
  const badCount = rows.some((row) => {
    if (kindOf(row) !== "rule_stocks" || !count) return false;
    const text = row.count?.trim() ?? "";
    return !/^\d+$/.test(text) || Number(text) < (count.min ?? 1) || Number(text) > (count.max ?? 100);
  });
  if (badCount) return `Use de ${count?.min} a ${count?.max} ações na regra.`;
  if (targetsTotal(rows) > max) return `As metas somam ${targetsTotal(rows)}%: o máximo é ${max}%.`;
  return null;
}

export type ParamPill = {
  key: string;
  label: string;
  value: string;
  /** O valor difere do padrão da estratégia */
  changed: boolean;
};

const valueChanged = (value: StrategyParamValue | undefined, standard: StrategyParamValue) =>
  Array.isArray(value) && Array.isArray(standard) ? !sameList(value, standard) : value !== standard;

/** Quantos alvos aparecem por extenso na etiqueta antes de virar "N ações". */
const VISIBLE_TARGETS = 3;

/** Os alvos como a etiqueta os lê: "BOVA11 40%, Tesouro prefixado 20%", ou só a contagem quando são muitos. */
export const targetsSummary = (targets: readonly AssetTarget[]) =>
  targets.length <= VISIBLE_TARGETS
    ? targets
        .map(
          (target) =>
            `${kindOf(target) === "stock" ? target.ticker : TARGET_KIND_LABELS[kindOf(target)]} ${target.target_pct}%`,
        )
        .join(", ")
    : `${targets.length} ${targets.every((target) => kindOf(target) === "stock") ? "ações" : "alvos"}`;

/** Um resumo curto de cada parâmetro ("Média curta 20 dias"), marcando o que saiu do padrão. */
export function paramPills(strategy: StrategyInfo, values: ParamValues): ParamPill[] {
  return strategy.params
    .filter((param) => !hiddenByChoice(param, values))
    .map((param) => {
      const value = values[param.key] ?? param.default;
      const text =
        param.kind === "choice"
          ? (param.options?.find((option) => option.value === value)?.label ?? paramText(value))
          : Array.isArray(value)
            ? param.kind === "targets"
              ? targetsSummary(targetList(value))
              : `${value.length} ${value.length === 1 ? "ação" : "ações"}`
            : typeof value === "number"
              ? unitText(param.unit, value)
              : typeof value === "boolean"
                ? value
                  ? "ligado"
                  : "desligado"
                : value;
      return { key: param.key, label: param.label, value: text, changed: valueChanged(value, param.default) };
    });
}
