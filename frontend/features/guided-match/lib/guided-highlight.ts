import { useSyncExternalStore } from "react";

/** O que o jogador escolheu sobre a ajuda da partida guiada, igual para todos os objetivos. */
type HighlightState = {
  /** O destaque do próximo passo está ligado */
  enabled: boolean;
  panelOpen: boolean;
  dismissedDone: readonly string[];
};

const initial: HighlightState = { enabled: true, panelOpen: true, dismissedDone: [] };
let state = initial;
const listeners = new Set<() => void>();

function update(patch: Partial<HighlightState>) {
  state = { ...state, ...patch };
  listeners.forEach((listener) => listener());
}

function subscribe(listener: () => void) {
  listeners.add(listener);
  return () => void listeners.delete(listener);
}

export const setHighlightEnabled = (enabled: boolean) => update({ enabled });
export const setPanelOpen = (panelOpen: boolean) => update({ panelOpen });
export const dismissDone = (objectiveId: string) => update({ dismissedDone: [...state.dismissedDone, objectiveId] });
export const resetHighlight = () => update(initial);

export function useHighlightState() {
  return useSyncExternalStore(subscribe, () => state);
}
