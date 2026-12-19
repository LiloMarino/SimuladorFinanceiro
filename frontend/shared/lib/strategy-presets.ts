import { displayNumber } from "@/shared/lib/utils/display";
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

/** A maior nota que a escala mostra: o teto da faixa do sorteio. */
export const SCORE_MAX = 25;

/** Os cortes da escala de nota: cada nível vai de um corte ao próximo. */
export const SCORE_CUTS = [0, 10, 13, 16, 20, SCORE_MAX] as const;

/** A faixa de nota de cada nível, na escala de 0 a 25. */
export const LEVEL_RANGE: Record<StrategyPresetLevel, { from: number; to: number }> = {
  easy: { from: SCORE_CUTS[0], to: SCORE_CUTS[1] },
  medium: { from: SCORE_CUTS[1], to: SCORE_CUTS[2] },
  hard: { from: SCORE_CUTS[2], to: SCORE_CUTS[3] },
  very_hard: { from: SCORE_CUTS[3], to: SCORE_CUTS[4] },
  legendary: { from: SCORE_CUTS[4], to: SCORE_CUTS[5] },
};

/** As cores de cada nível: o ponto e a faixa cheios, a faixa clara para o que fica fora da seleção e o texto. */
export const LEVEL_COLOR: Record<StrategyPresetLevel, { solid: string; soft: string; text: string }> = {
  easy: { solid: "bg-success", soft: "bg-success-soft", text: "text-success" },
  medium: { solid: "bg-warning", soft: "bg-warning-soft", text: "text-warning" },
  hard: { solid: "bg-destructive", soft: "bg-destructive-soft", text: "text-destructive" },
  very_hard: { solid: "bg-very-hard", soft: "bg-very-hard-soft", text: "text-very-hard" },
  legendary: { solid: "bg-legendary", soft: "bg-legendary-soft", text: "text-legendary" },
};

/** Os níveis que têm ao menos um preset nas estratégias da lista. */
export function presetLevels(strategies: StrategyInfo[]): Set<StrategyPresetLevel> {
  return new Set(strategies.flatMap((strategy) => strategy.presets.map((preset) => preset.level)));
}

/** A dica do nível sem preset: "Nenhum preset chega a nota 20 ainda". */
export function emptyLevelHint(level: StrategyPresetLevel): string {
  const { from } = LEVEL_RANGE[level];
  return from === 0 ? `Nenhum preset de nível ${LEVEL_LABEL[level]} ainda` : `Nenhum preset chega a nota ${from} ainda`;
}

/** A nota com uma casa decimal, como a tela a mostra. O sorteio filtra por esta mesma nota, então o que está escrito é o que vale. */
export const roundScore = (score: number) => Math.round(score * 10) / 10;

const formatScore = (score: number) => displayNumber(roundScore(score), 1);

/** A nota do preset: "Nota 17,6". */
export const scoreText = (preset: StrategyPreset) => `Nota ${formatScore(preset.score)}`;

/** A faixa de 95 em 100 medições da nota do preset: "entre 14,5 e 20,1". */
export const scoreRangeText = (preset: StrategyPreset) =>
  `entre ${formatScore(preset.score_low)} e ${formatScore(preset.score_high)}`;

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

export const DEFAULT_DRAW: PresetDraw = { by: "level", level: "all", min: 10, max: SCORE_MAX };

/** Um sorteável: o preset e a estratégia a que ele pertence. */
export type PresetEntry = { strategy: StrategyInfo; preset: StrategyPreset };

/** Os presets de todas as estratégias da lista, sem filtro. */
export function allEntries(strategies: StrategyInfo[]): PresetEntry[] {
  return strategies.flatMap((strategy) => strategy.presets.map((preset) => ({ strategy, preset })));
}

/** Os presets de todas as estratégias da lista que o sorteio escolhido deixa entrar. */
export function presetPool(strategies: StrategyInfo[], draw: PresetDraw): PresetEntry[] {
  const allowed = ({ preset }: PresetEntry) =>
    draw.by === "level"
      ? draw.level === "all" || preset.level === draw.level
      : roundScore(preset.score) >= draw.min && roundScore(preset.score) <= draw.max;
  return allEntries(strategies).filter(allowed);
}

/** Por que o sorteio não pode rodar, numa frase; nulo quando há com o que sortear. */
export function drawProblem(draw: PresetDraw, strategies: StrategyInfo[]): string | null {
  const poolSize = presetPool(strategies, draw).length;
  if (draw.by === "score") {
    if (!Number.isFinite(draw.min) || !Number.isFinite(draw.max)) return "Informe a nota mínima e a máxima.";
    if (draw.min > draw.max) return "A nota mínima não pode passar da máxima.";
    if (poolSize > 0) return null;
    const range = `entre ${displayNumber(draw.min, 1)} e ${displayNumber(draw.max, 1)}`;
    const best = allEntries(strategies).reduce<PresetEntry | undefined>(
      (top, entry) => (top === undefined || entry.preset.score > top.preset.score ? entry : top),
      undefined,
    );
    if (best === undefined) return `Nenhuma configuração tem nota ${range}.`;
    return `Nenhuma configuração tem nota ${range}. A mais alta é ${best.strategy.name} · ${best.preset.name}, com ${formatScore(best.preset.score)}.`;
  }
  if (poolSize > 0) return null;
  return draw.level === "all" ? "Nenhum bot disponível." : `Nenhum bot de nível ${LEVEL_LABEL[draw.level]}.`;
}
