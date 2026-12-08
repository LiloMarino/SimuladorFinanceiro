import type { StatementPage } from "@/types";

/** O que a consulta pede de uma página: onde ela começa e o corte da primeira (ausente na primeira). */
export type StatementPageParam = {
  offset: number;
  asOfId: number | null;
};

/** A primeira página vai sem corte: o servidor o escolhe e o devolve em `as_of_id`. */
export const FIRST_STATEMENT_PAGE: StatementPageParam = { offset: 0, asOfId: null };

/**
 * A página seguinte começa depois das linhas já carregadas e repete o corte da primeira página,
 * então a lista inteira lê o extrato do mesmo momento.
 */
export function nextStatementPageParam(pages: StatementPage[]): StatementPageParam | undefined {
  const first = pages[0];
  const last = pages.at(-1);
  if (!first || !last) return undefined;
  const loaded = pages.reduce((sum, page) => sum + page.items.length, 0);
  return loaded < last.total ? { offset: loaded, asOfId: first.as_of_id } : undefined;
}
