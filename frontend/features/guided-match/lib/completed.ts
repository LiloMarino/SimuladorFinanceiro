import { useSyncExternalStore } from "react";

const STORAGE_KEY = "guided-tutorials-done";
const listeners = new Set<() => void>();

function readRaw() {
  try {
    return localStorage.getItem(STORAGE_KEY) ?? "";
  } catch {
    return "";
  }
}

// Sem armazenamento disponível, o ✓ vale até o fim da sessão da página
let memory = "";
let useMemory = false;

function currentRaw() {
  return useMemory ? memory : readRaw();
}

/** Os tutoriais concluídos neste navegador, em ordem de conclusão. */
export function parseCompleted(raw: string) {
  return raw === "" ? [] : raw.split(",");
}

export function markCompleted(id: string) {
  const next = [...new Set([...parseCompleted(currentRaw()), id])].join(",");
  try {
    localStorage.setItem(STORAGE_KEY, next);
  } catch {
    useMemory = true;
    memory = next;
  }
  listeners.forEach((listener) => listener());
}

function subscribe(listener: () => void) {
  listeners.add(listener);
  return () => void listeners.delete(listener);
}

/** Ids dos tutoriais já concluídos; muda quando um termina. */
export function useCompletedTutorials() {
  const raw = useSyncExternalStore(subscribe, currentRaw, currentRaw);
  return parseCompleted(raw);
}
