import type { CandlePattern, CandlePatterns, IndicatorSettings, PatternStats } from "@/types";
import { displayDayMonth } from "@/shared/lib/utils/display";
import { MIN_SAMPLE, PATTERN_INFO, type PatternReliability } from "./candle-patterns";

/** Os padrões que terminam dentro do período (de `from` em diante; sem `from`, todos). */
export function patternsSince(patterns: CandlePattern[], from: string | null) {
  return from === null ? patterns : patterns.filter((pattern) => pattern.end >= from);
}

const RELIABILITY_RANK: Record<PatternReliability, number> = { low: 0, medium: 1, high: 2 };

/** A menor confiabilidade que cada escolha de "Quais mostrar" deixa passar. */
const LOWEST_RANK: Record<IndicatorSettings["pattern_strength"], number> = {
  strong: RELIABILITY_RANK.high,
  medium: RELIABILITY_RANK.medium,
  all: RELIABILITY_RANK.low,
};

const rankOf = (pattern: CandlePattern) => RELIABILITY_RANK[PATTERN_INFO[pattern.code].reliability];

/**
 * Os padrões que o gráfico mostra, nenhum deles dividindo vela com outro. Os com lado passam pela
 * confiabilidade escolhida; os de indecisão (doji e pião) seguem só a chave própria.
 */
export function shownPatterns(
  patterns: CandlePattern[],
  strength: IndicatorSettings["pattern_strength"],
  showIndecision: boolean,
) {
  return withoutOverlap(
    patterns.filter((pattern) =>
      pattern.direction === "neutral" ? showIndecision : rankOf(pattern) >= LOWEST_RANK[strength],
    ),
  );
}

/** Quem vem antes fica com a vela: com lado, mais confiável, com mais velas e, por fim, mais recente. */
function byPriority(a: CandlePattern, b: CandlePattern) {
  return (
    Number(a.direction === "neutral") - Number(b.direction === "neutral") ||
    rankOf(b) - rankOf(a) ||
    PATTERN_INFO[b.code].candles.length - PATTERN_INFO[a.code].candles.length ||
    b.end.localeCompare(a.end)
  );
}

/** Aceita os padrões por prioridade, pulando o que divide vela com um já aceito; a ordem da lista se mantém. */
function withoutOverlap(patterns: CandlePattern[]) {
  // Dois intervalos que se cruzam dividem o começo de um deles: basta marcar os dias de começo e de fim
  const days = [...new Set(patterns.flatMap((pattern) => [pattern.start, pattern.end]))].sort();
  const position = new Map(days.map((day, index) => [day, index]));
  const taken = new Uint8Array(days.length);
  const kept = new Set<CandlePattern>();
  for (const pattern of [...patterns].sort(byPriority)) {
    const from = position.get(pattern.start)!;
    const to = position.get(pattern.end)! + 1;
    if (taken.subarray(from, to).includes(1)) continue;
    taken.fill(1, from, to);
    kept.add(pattern);
  }
  return patterns.filter((pattern) => kept.has(pattern));
}

/** Quantos padrões do período já tiveram o lado conferido e quantos acertaram. */
export function periodScore(patterns: CandlePattern[]) {
  const checked = patterns.filter((pattern) => pattern.hit !== null);
  return { hits: checked.filter((pattern) => pattern.hit).length, checked: checked.length };
}

export function statsOf(patterns: CandlePatterns | undefined, code: CandlePattern["code"]): PatternStats {
  return patterns?.stats.find((stats) => stats.code === code) ?? { code, checked: 0, hits: 0 };
}

/** A taxa de acerto só sai quando a amostra sustenta: abaixo disso é `null`. */
export function hitRate(stats: PatternStats) {
  return stats.checked >= MIN_SAMPLE ? stats.hits / stats.checked : null;
}

/**
 * O acerto do padrão contra o de um pregão qualquer para o mesmo lado, lido nos percentuais que a tela
 * mostra. Abaixo de 5 pontos não há diferença; daí em diante ela só conta quando passa do que a sorte
 * explica com aquela amostra (100 ÷ √n pontos: 22 com 20 casos, 5 com 400). Sem amostra dos dois, é `null`.
 */
export function baselineComparison(stats: PatternStats, baseline: CandlePatterns["baseline"], side: "up" | "down") {
  const rate = hitRate(stats);
  if (rate === null || baseline.checked < MIN_SAMPLE) return null;
  const base = baseline[side] / baseline.checked;
  const gap = Math.round(rate * 100) - Math.round(base * 100);
  const luck = 100 / Math.sqrt(stats.checked);
  const verdict = Math.abs(gap) < SMALL_GAP ? "same" : Math.abs(gap) < luck ? "luck" : gap > 0 ? "better" : "worse";
  return { rate: base, sessions: baseline.checked, verdict } as const;
}

/** Pontos percentuais. */
const SMALL_GAP = 5;

/** O padrão que cobre o dia (inclusive os de várias velas), o mais recente primeiro. */
export function patternOn(patterns: CandlePattern[], day: string) {
  return [...patterns].reverse().find((pattern) => pattern.start <= day && day <= pattern.end);
}

/** O período mais largo que passa a ter padrões: a sugestão do aviso de período vazio. */
export function nextScaleWithPatterns<S extends string>(
  scales: readonly S[],
  current: S,
  count: (scale: S) => number,
): { scale: S; count: number } | null {
  for (const scale of scales.slice(scales.indexOf(current) + 1)) {
    const found = count(scale);
    if (found > 0) return { scale, count: found };
  }
  return null;
}

/** "26–27 dez", ou "27 jan" quando o padrão cabe numa vela só. */
export function displayPatternDays(pattern: Pick<CandlePattern, "start" | "end">) {
  if (pattern.start === pattern.end) return displayDayMonth(pattern.end);
  const start = displayDayMonth(pattern.start);
  const end = displayDayMonth(pattern.end);
  const [startDay, startMonth] = start.split(" ");
  const [, endMonth] = end.split(" ");
  return startMonth === endMonth ? `${startDay}–${end}` : `${start} – ${end}`;
}
