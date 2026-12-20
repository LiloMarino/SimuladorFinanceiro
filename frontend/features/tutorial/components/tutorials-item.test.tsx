import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import { TutorialsItem } from "./tutorials-item";

const render = (simulationActive: boolean) =>
  renderToStaticMarkup(<TutorialsItem simulationActive={simulationActive} onOpen={vi.fn()} />);

describe("TutorialsItem", () => {
  it("fora de partida leva à lista de tutoriais", () => {
    const html = render(false);
    expect(html).toContain("Tutoriais jogáveis");
    expect(html).not.toContain(" disabled=");
  });

  it("com partida em andamento diz que fica no lobby e não abre", () => {
    const html = render(true);
    expect(html).toContain("Tutoriais: disponível no lobby");
    expect(html).toContain(" disabled=");
  });
});
