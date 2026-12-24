import { describe, expect, it } from "vitest";
import { CONCEPTS } from "@/shared/lib/concepts";
import { topicList, type Topic } from "./topics";

const ROOT = "../../../../docs/docs/";

const sources = import.meta.glob<string>("../../../../docs/docs/**/*.{md,mdx}", {
  query: "?raw",
  import: "default",
  eager: true,
});

/** O endereço que o site dá à página: o `slug` do frontmatter ou o caminho do arquivo sem a extensão. */
function pageAddress(file: string, source: string) {
  const path = file.slice(ROOT.length).replace(/\.mdx?$/, "");
  const frontmatter = /^---\r?\n([\s\S]*?)\r?\n---/.exec(source)?.[1] ?? "";
  const slug = /^slug:\s*(\S+)/m.exec(frontmatter)?.[1];
  if (slug === undefined) return path;
  // O slug com barra parte da raiz da docs; sem barra, da pasta da página
  return slug.startsWith("/") ? slug.slice(1) : path.replace(/[^/]*$/, slug);
}

// O arquivo que começa com "_" é trecho importado por outras páginas e não tem endereço
const addresses = new Set(
  Object.entries(sources)
    .filter(([file]) => !/\/_[^/]*$/.test(file))
    .map(([file, source]) => pageAddress(file, source)),
);

const missing = (links: readonly (string | undefined)[]) =>
  links.filter((link) => link !== undefined && !addresses.has(link.replace(/#.*$/, "")));

describe("endereços da documentação", () => {
  it("leva cada tópico do Como jogar a uma página que existe", () => {
    expect(missing(topicList.map((topic: Topic) => topic.docs))).toEqual([]);
  });

  it("leva cada conceito a uma página que existe", () => {
    expect(missing(Object.values(CONCEPTS).map((concept) => concept.docs))).toEqual([]);
  });

  it("reconhece a introdução pelo endereço da raiz, que é o do slug dela", () => {
    expect(addresses.has("")).toBe(true);
    expect(addresses.has("intro")).toBe(false);
  });
});
