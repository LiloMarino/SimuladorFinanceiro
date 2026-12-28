import type { BacktestProgressEvent, BacktestStatus } from "@/types";

export const EMPTY_STATUS: BacktestStatus = { progress: null, participants: [], points: [], failures: [] };

/** Soma ao andamento guardado o que o aviso trouxe de novo; ponto e falha já guardados não entram duas vezes. */
export function applyProgress(current: BacktestStatus, event: BacktestProgressEvent): BacktestStatus {
  const lastDay = current.points.at(-1)?.day ?? "";
  return {
    ...current,
    progress: event.progress,
    points: [...current.points, ...event.points.filter((point) => point.day > lastDay)],
    failures: [
      ...current.failures,
      ...event.failures.filter(
        ({ nickname, day }) => !current.failures.some((known) => known.nickname === nickname && known.day === day),
      ),
    ],
  };
}
