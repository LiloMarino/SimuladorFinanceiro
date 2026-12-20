import { useSyncExternalStore } from "react";

let open = false;
const listeners = new Set<() => void>();

function set(next: boolean) {
  open = next;
  listeners.forEach((listener) => listener());
}

function subscribe(listener: () => void) {
  listeners.add(listener);
  return () => void listeners.delete(listener);
}

/** A lista de tutoriais abre do lobby e do Como jogar; uma só janela atende os dois. */
export const openTutorialsList = () => set(true);
export const closeTutorialsList = () => set(false);

export function useTutorialsListOpen() {
  return useSyncExternalStore(subscribe, () => open);
}
