import { useSyncExternalStore } from "react";

/** O que o jogador pediu para ver no destaque: o objetivo cujo "Mostrar onde" está aceso. */
type HighlightState = { shownObjective: string | null; dismissedDone: readonly string[] };

let state: HighlightState = { shownObjective: null, dismissedDone: [] };
const listeners = new Set<() => void>();

function update(patch: Partial<HighlightState>) {
  state = { ...state, ...patch };
  listeners.forEach((listener) => listener());
}

function subscribe(listener: () => void) {
  listeners.add(listener);
  return () => void listeners.delete(listener);
}

export const showWhere = (objectiveId: string) => update({ shownObjective: objectiveId });
export const hideWhere = () => update({ shownObjective: null });
export const dismissDone = (objectiveId: string) => update({ dismissedDone: [...state.dismissedDone, objectiveId] });
export const resetHighlight = () => update({ shownObjective: null, dismissedDone: [] });

export function useHighlightState() {
  return useSyncExternalStore(subscribe, () => state);
}
