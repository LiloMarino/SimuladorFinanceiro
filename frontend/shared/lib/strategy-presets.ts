import { hiddenByChoice, sameValues, type ParamValues } from "@/shared/lib/strategy-params";
import type { StrategyInfo, StrategyPreset, StrategyPresetLevel } from "@/types";

/** Como cada nível aparece na tela. */
export const LEVEL_LABEL: Record<StrategyPresetLevel, string> = {
  easy: "Fácil",
  medium: "Médio",
  hard: "Difícil",
  very_hard: "Muito difícil",
  legendary: "Lendário",
};

/** Os níveis, do mais fácil ao mais difícil. */
export const LEVELS = Object.keys(LEVEL_LABEL) as StrategyPresetLevel[];

/** A nota a partir da qual cada nível começa; o Fácil é tudo o que fica abaixo do Médio. */
const LEVEL_MIN_SCORE: Record<StrategyPresetLevel, number | null> = {
  easy: null,
  medium: 10,
  hard: 13,
  very_hard: 16,
  legendary: 20,
};

/** Os níveis que têm ao menos um preset nas estratégias da lista. */
export function presetLevels(strategies: StrategyInfo[]): Set<StrategyPresetLevel> {
  return new Set(strategies.flatMap((strategy) => strategy.presets.map((preset) => preset.level)));
}

/** A dica do nível sem preset: "Nenhum preset chega a nota 20 ainda". */
export function emptyLevelHint(level: StrategyPresetLevel): string {
  const min = LEVEL_MIN_SCORE[level];
  return min === null
    ? `Nenhum preset de nível ${LEVEL_LABEL[level]} ainda`
    : `Nenhum preset chega a nota ${min} ainda`;
}

/** A nota como a tela a lê: inteira. O sorteio filtra por esta mesma nota, então o que está escrito é o que vale. */
const shownScore = (score: number) => Math.round(score);

/** A nota do preset com a faixa de 95 em 100 medições: "Nota 18 (13 a 22)". */
export const scoreText = (preset: StrategyPreset) =>
  `Nota ${shownScore(preset.score)} (${shownScore(preset.score_low)} a ${shownScore(preset.score_high)})`;

/** Os valores dos parâmetros iguais aos de um preset, olhando só o que o formulário mostra com a escolha atual. */
function matches(strategy: StrategyInfo, preset: StrategyPreset, values: ParamValues) {
  const shown = strategy.params.filter((param) => !hiddenByChoice(param, values)).map((param) => param.key);
  const pick = (all: ParamValues): ParamValues =>
    Object.fromEntries(shown.flatMap((key) => (all[key] === undefined ? [] : [[key, all[key]] as const])));
  return sameValues(pick(preset.params), pick(values));
}

/** O preset cujos parâmetros são os do formulário; nenhum quando o jogador ajustou algo fora de todos eles. */
export function matchingPreset(strategy: StrategyInfo, values: ParamValues | null): StrategyPreset | undefined {
  if (values === null) return undefined;
  return strategy.presets.find((preset) => matches(strategy, preset, values));
}

/**
 * O que o sorteio do lote considera: o nível (ou todos) ou a faixa de nota.
 * Guarda os dois jeitos ao mesmo tempo: trocar de um para o outro não perde o que foi digitado.
 */
export type PresetDraw = {
  by: "level" | "score";
  level: StrategyPresetLevel | "all";
  min: number;
  max: number;
};

export const DEFAULT_DRAW: PresetDraw = { by: "level", level: "all", min: 10, max: 30 };

/** Um sorteável: o preset e a estratégia a que ele pertence. */
export type PresetEntry = { strategy: StrategyInfo; preset: StrategyPreset };

/** Os presets de todas as estratégias da lista que o sorteio escolhido deixa entrar. */
export function presetPool(strategies: StrategyInfo[], draw: PresetDraw): PresetEntry[] {
  const allowed = (preset: StrategyPreset) =>
    draw.by === "level"
      ? draw.level === "all" || preset.level === draw.level
      : shownScore(preset.score) >= draw.min && shownScore(preset.score) <= draw.max;
  return strategies.flatMap((strategy) => strategy.presets.filter(allowed).map((preset) => ({ strategy, preset })));
}

/** Por que o sorteio não pode rodar, numa frase; nulo quando há com o que sortear. */
export function drawProblem(draw: PresetDraw, poolSize: number): string | null {
  if (draw.by === "score") {
    if (!Number.isFinite(draw.min) || !Number.isFinite(draw.max)) return "Informe a nota mínima e a máxima.";
    if (draw.min > draw.max) return "A nota mínima não pode passar da máxima.";
    if (poolSize === 0) return `Nenhum bot com nota entre ${draw.min} e ${draw.max}.`;
    return null;
  }
  if (poolSize > 0) return null;
  return draw.level === "all" ? "Nenhum bot disponível." : `Nenhum bot de nível ${LEVEL_LABEL[draw.level]}.`;
}
