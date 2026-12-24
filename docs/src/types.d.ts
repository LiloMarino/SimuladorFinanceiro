// O pacote pronto do Scalar leva o próprio CSS e não publica tipos ao lado
declare module "*/standalone.esm.js" {
  export const createApiReference: typeof import("@scalar/api-reference").createApiReference;
}

// A consulta ao índice da busca, que o plugin usa por dentro e publica sem tipos
declare module "@easyops-cn/docusaurus-search-local/dist/client/client/theme/searchByWorker" {
  /** Página, título ou trecho do índice: `t` é o texto, `u` o endereço, `h` a âncora e `b` o caminho no menu */
  export type SearchDocument = { i: number; t: string; u: string; h?: string; s?: string; b?: string[] };
  export type SearchResult = {
    document: SearchDocument;
    /** 0 título da página, 1 título de seção, 2 descrição, 3 palavras-chave, 4 texto */
    type: 0 | 1 | 2 | 3 | 4;
    page: SearchDocument | false | undefined;
    metadata: Record<string, Record<string, { position: [number, number][] }>>;
    tokens: string[];
  };
  export function fetchIndexesByWorker(versionUrl: string, searchContext: string): Promise<void>;
  export function searchByWorker(
    versionUrl: string,
    searchContext: string,
    input: string,
    limit: number,
  ): Promise<SearchResult[]>;
}

declare module "@easyops-cn/docusaurus-search-local/dist/client/client/utils/getStemmedPositions" {
  import type { SearchResult } from "@easyops-cn/docusaurus-search-local/dist/client/client/theme/searchByWorker";
  export function getStemmedPositions(metadata: SearchResult["metadata"], field: "t"): [number, number][];
}

declare module "@easyops-cn/docusaurus-search-local/dist/client/client/utils/highlightStemmed" {
  /** HTML com o texto já escapado e os termos encontrados em `<mark>` */
  export function highlightStemmed(
    content: string,
    positions: [number, number][],
    tokens: string[],
    maxLength?: number,
  ): string;
}
