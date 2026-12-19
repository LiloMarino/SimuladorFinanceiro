import type { MonteCarloSetup } from "@/types";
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

/** A parte da memória do computador a partir da qual a rodada pode travá-lo. */
export const MEMORY_WARNING_SHARE = 0.8;

/** Quantos processos a rodada usa de fato: o escolhido (nulo é o automático), nunca mais que um por futuro. */
export function roundProcesses(
  futures: Pick<MonteCarloSetup, "auto_processes">,
  chosen: number | null,
  futureCount: number,
) {
  return Math.max(1, Math.min(chosen ?? futures.auto_processes, futureCount));
}

/** A memória, em MB, de todos os processos da rodada: base mais, por ano de cada futuro, a parte fixa e a de cada estratégia. */
export function estimateMemoryMb(
  futures: Pick<
    MonteCarloSetup,
    "process_memory_base_mb" | "process_memory_per_year_mb" | "process_memory_per_strategy_year_mb"
  >,
  processes: number,
  years: number,
  strategies: number,
) {
  const perProcess =
    futures.process_memory_base_mb +
    years * (futures.process_memory_per_year_mb + strategies * futures.process_memory_per_strategy_year_mb);
  return perProcess * processes;
}

/** "2,4 GB" ou "640 MB": a memória em palavras curtas. */
export function displayMemory(megabytes: number) {
  if (megabytes < 1024) return `${Math.round(megabytes)} MB`;
  return `${(megabytes / 1024).toLocaleString("pt-BR", { maximumFractionDigits: 1 })} GB`;
}

/** "1 processo" / "6 processos". */
export function displayProcesses(processes: number) {
  return processes === 1 ? "1 processo" : `${processes} processos`;
}
