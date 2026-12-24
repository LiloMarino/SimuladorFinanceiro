import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { Explanation } from "@/shared/lib/concepts";
import { ConceptCard } from "./concept-term";

const term: Explanation = { name: "Aquisição hostil", summary: "Um tipo de partida." };

const render = (concept: Explanation, now?: string) =>
  renderToStaticMarkup(<ConceptCard concept={concept} now={now} onOpenTopic={() => undefined} />);

describe("ConceptCard", () => {
  it("sem partida, tópico nem documentação, mostra só o que o termo é", () => {
    const html = render(term);

    expect(html).toContain("Aquisição hostil");
    expect(html).toContain("Um tipo de partida.");
    expect(html).not.toContain("Na partida agora");
    expect(html).not.toContain("Como jogar");
    expect(html).not.toContain("Saiba mais");
  });

  it("com tópico e sem partida, oferece o Como jogar", () => {
    const html = render({ ...term, topic: "welfare" });

    expect(html).toContain("Como jogar");
    expect(html).not.toContain("Na partida agora");
  });

  it("com a partida escrita, mostra como o termo está nela", () => {
    const html = render(term, "Selic de 10%.");

    expect(html).toContain("Na partida agora");
    expect(html).toContain("Selic de 10%.");
  });
});
