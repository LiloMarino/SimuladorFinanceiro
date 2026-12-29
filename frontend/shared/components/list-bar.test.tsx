import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { ListBar } from "./list-bar";

const render = (activeFilterCount: number) =>
  renderToStaticMarkup(
    <ListBar
      search=""
      onSearchChange={() => undefined}
      placeholder="Buscar ticker ou nome"
      summary="5 de 87 ativos"
      activeFilterCount={activeFilterCount}
      onClearFilters={() => undefined}
    />,
  );

describe("ListBar", () => {
  it("mostra a busca e o resumo da lista", () => {
    const html = render(0);
    expect(html).toContain('placeholder="Buscar ticker ou nome"');
    expect(html).toContain("5 de 87 ativos");
  });

  it("sem filtro ligado não oferece Limpar filtros", () => {
    expect(render(0)).not.toContain("Limpar filtros");
  });

  it("com filtro ligado, Limpar filtros leva o número de filtros", () => {
    expect(render(3)).toMatch(/Limpar filtros<span[^>]*>3<\/span>/);
  });
});
