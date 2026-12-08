import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { StockListBar } from "./stock-list-bar";

const render = (activeFilterCount: number) =>
  renderToStaticMarkup(
    <StockListBar
      search=""
      onSearchChange={() => undefined}
      visibleCount={5}
      totalCount={87}
      activeFilterCount={activeFilterCount}
      onClearFilters={() => undefined}
    />,
  );

describe("StockListBar", () => {
  it("o resumo diz quantos ativos aparecem entre os da base", () => {
    const html = render(0);
    expect(html).toContain("<strong");
    expect(html).toContain(">5</strong> de 87 ativos");
  });

  it("sem filtro ligado não oferece Limpar filtros", () => {
    expect(render(0)).not.toContain("Limpar filtros");
  });

  it("com filtro ligado, Limpar filtros leva o número de filtros", () => {
    expect(render(3)).toMatch(/Limpar filtros<span[^>]*>3<\/span>/);
  });
});
