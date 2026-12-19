import { displaySecondsLeft } from "./period";

/** Os atalhos de quantidade de futuros: cada um preenche o campo. */
export const FUTURE_COUNT_SHORTCUTS = [20, 50, 100] as const;

/**
 * A margem de erro, em pontos percentuais, de um "ganhou em X% dos futuros" com N futuros sorteados.
 * É o pior caso da amostra: 98 ÷ √N pontos (20 futuros → ±22, 50 → ±14, 100 → ±10).
 */
export function marginOfError(futureCount: number) {
  return futureCount > 0 ? Math.round(98 / Math.sqrt(futureCount)) : 0;
}

/** "77 de 100 futuros (77%)": quantos futuros o participante ganhou do 100% CDI, sempre com o tamanho da amostra. */
export function displayWins(wins: number, futures: number) {
  const percent = futures > 0 ? Math.round((wins / futures) * 100) : 0;
  return `${wins} de ${futures} futuros (${percent}%)`;
}

/** "3 anos" / "1 ano": o prazo de cada futuro. */
export function displayYears(years: number) {
  return years === 1 ? "1 ano" : `${years} anos`;
}

/** O tempo que a rodada já levou, em palavras curtas: "45 s" ou "12 min". */
export function displayElapsed(seconds: number) {
  return seconds < 90 ? `${Math.max(Math.round(seconds), 0)} s` : `${Math.round(seconds / 60)} min`;
}

/** O que falta para a rodada acabar; sem estimativa enquanto o primeiro futuro não termina. */
export function displayRoundLeft(secondsLeft: number | null) {
  return secondsLeft === null ? "calculando quanto falta" : `faltam ${displaySecondsLeft(secondsLeft)}`;
}
