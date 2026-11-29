import type { Suggestion } from "./completion";

/** As linhas que a lista flutuante mostra de uma vez. */
export const MAX_LIST_ROWS = 8;

/** As sugestões que cabem na lista: as primeiras do catálogo. */
export function listedOptions(options: readonly Suggestion[]): readonly Suggestion[] {
  return options.slice(0, MAX_LIST_ROWS);
}

/** O destaque depois de uma seta: anda dentro das linhas listadas e volta ao outro extremo ao passar da ponta. */
export function moveHighlight(index: number, count: number, direction: "up" | "down"): number {
  if (count === 0) return 0;
  const step = direction === "down" ? 1 : -1;
  return (index + step + count) % count;
}

/** O que falta da sugestão em destaque para completar a palavra em curso; é o texto fantasma do campo. */
export function ghostOf(token: string, highlighted: Suggestion | undefined): string {
  if (!highlighted) return "";
  if (!highlighted.value.toLowerCase().startsWith(token.toLowerCase())) return "";
  return highlighted.value.slice(token.length);
}
