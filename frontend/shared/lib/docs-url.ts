const DOCS_BASE = "https://lilomarino.github.io/SimuladorFinanceiro/";

/** Endereço de uma página da documentação, na versão deste executável quando ela está congelada. */
export function docsUrl(path: string) {
  const version = __GAME_VERSION__.split(".").slice(0, 2).join(".");
  if (!__DOCS_VERSIONS__.includes(version)) return `${DOCS_BASE}${path}`;
  // A introdução de uma versão é /X.Y, sem barra no fim
  return `${DOCS_BASE}${[version, path].filter(Boolean).join("/")}`;
}
