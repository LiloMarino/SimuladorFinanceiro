import { afterEach, describe, expect, it, vi } from "vitest";
import { docsUrl } from "./docs-url";

const BASE = "https://lilomarino.github.io/SimuladorFinanceiro/";

function build(gameVersion: string, docsVersions: string[]) {
  vi.stubGlobal("__GAME_VERSION__", gameVersion);
  vi.stubGlobal("__DOCS_VERSIONS__", docsVersions);
}

describe("docsUrl", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("aponta para a versão do executável quando ela tem docs", () => {
    build("5.1.3", ["5.2", "5.1"]);

    expect(docsUrl("como-usar/lobby")).toBe(`${BASE}5.1/como-usar/lobby`);
  });

  it("cai na última versão quando a do executável não tem docs", () => {
    build("5.3.0", ["5.2", "5.1"]);

    expect(docsUrl("como-usar/lobby")).toBe(`${BASE}como-usar/lobby`);
  });

  it("compara a versão menor inteira", () => {
    build("5.1.0", ["5.10"]);

    expect(docsUrl("como-usar/lobby")).toBe(`${BASE}como-usar/lobby`);
  });

  it("preserva âncora com acento", () => {
    build("5.1.0", ["5.1"]);

    expect(docsUrl("como-usar/multiplayer#amigos-não-conseguem-entrar")).toBe(
      `${BASE}5.1/como-usar/multiplayer#amigos-não-conseguem-entrar`,
    );
  });

  it("monta a raiz com e sem versão", () => {
    build("5.1.0", ["5.1"]);
    expect(docsUrl("")).toBe(`${BASE}5.1`);

    build("5.1.0", []);
    expect(docsUrl("")).toBe(BASE);
  });
});
