import type { SearchResult } from "@easyops-cn/docusaurus-search-local/dist/client/client/theme/searchByWorker";
import { getStemmedPositions } from "@easyops-cn/docusaurus-search-local/dist/client/client/utils/getStemmedPositions";
import { highlightStemmed } from "@easyops-cn/docusaurus-search-local/dist/client/client/utils/highlightStemmed";

const PAGE_TITLE = 0;
const SECTION_TITLE = 1;
const EXCERPT_LENGTH = 110;

export type SearchHit = { href: string; html: string; section: string | null };
export type SearchGroup = {
  url: string;
  title: string;
  path: string;
  /** O título com o termo marcado, quando a própria página é um resultado */
  titleHtml: string | null;
  hits: SearchHit[];
};

/** Junta os resultados por página, na ordem em que o índice os devolve. */
export function groupByPage(results: SearchResult[]): SearchGroup[] {
  const groups = new Map<string, SearchGroup>();
  for (const { document, type, page, metadata, tokens } of results) {
    const owner = page || document;
    const group = groups.get(owner.u) ?? {
      url: owner.u,
      title: owner.t,
      path: (owner.b ?? []).join(" › "),
      titleHtml: null,
      hits: [],
    };
    groups.set(owner.u, group);

    const html = highlightStemmed(document.t, getStemmedPositions(metadata, "t"), tokens, EXCERPT_LENGTH);
    if (type === PAGE_TITLE) group.titleHtml = html;
    else {
      const section = type === SECTION_TITLE || document.s === owner.t ? null : document.s;
      group.hits.push({ href: document.u + (document.h ?? ""), html, section: section ?? null });
    }
  }
  return [...groups.values()];
}
