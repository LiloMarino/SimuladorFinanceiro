import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, describe, expect, it, vi } from "vitest";

const loadFresh = async () => {
  vi.resetModules();
  return import("./completed");
};

describe("tutoriais concluídos", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("lê a lista separada por vírgula", async () => {
    const { parseCompleted } = await loadFresh();
    expect(parseCompleted("")).toEqual([]);
    expect(parseCompleted("a,b")).toEqual(["a", "b"]);
  });

  it("guarda o ✓ no navegador sem repetir o id", async () => {
    const store = new Map<string, string>();
    vi.stubGlobal("localStorage", {
      getItem: (key: string) => store.get(key) ?? null,
      setItem: (key: string, value: string) => void store.set(key, value),
    });
    const { markCompleted } = await loadFresh();
    markCompleted("first-match");
    markCompleted("first-match");
    markCompleted("other");
    expect(store.get("guided-tutorials-done")).toBe("first-match,other");
  });

  it("sem armazenamento disponível o ✓ vale na memória da página", async () => {
    const blocked = () => {
      throw new Error("bloqueado");
    };
    vi.stubGlobal("localStorage", { getItem: blocked, setItem: blocked });
    const { markCompleted, useCompletedTutorials } = await loadFresh();
    markCompleted("first-match");
    const Probe = () => createElement("span", null, useCompletedTutorials().join("|"));
    expect(renderToStaticMarkup(createElement(Probe))).toBe("<span>first-match</span>");
  });
});
