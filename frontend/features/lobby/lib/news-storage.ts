const STORAGE_KEY = "news-seen-version";

/** A última versão cujas novidades este navegador já viu. */
export function loadSeenVersion(): string | null {
  try {
    return localStorage.getItem(STORAGE_KEY);
  } catch {
    return null;
  }
}

export function saveSeenVersion(version: string) {
  try {
    localStorage.setItem(STORAGE_KEY, version);
  } catch {
    // Sem armazenamento (aba privada, dados bloqueados): o aviso volta na próxima visita
  }
}
