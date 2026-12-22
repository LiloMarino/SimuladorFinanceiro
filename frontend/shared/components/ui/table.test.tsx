import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "./table";

const render = (density?: "default" | "compact") =>
  renderToStaticMarkup(
    <Table {...(density ? { density } : {})}>
      <TableHeader>
        <TableRow>
          <TableHead>Ativo</TableHead>
          <TableHead variant="tinted">Proventos</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        <TableRow>
          <TableCell>PETR4</TableCell>
          <TableCell>R$ 1,00</TableCell>
        </TableRow>
      </TableBody>
    </Table>,
  );

describe("Table density", () => {
  it("sem densidade, as células têm 16 px de cada lado", () => {
    const html = render();
    expect(html).toContain("px-4");
    expect(html).not.toContain("px-3");
    expect(html).not.toContain("px-2.5");
  });

  it("a densidade padrão é igual a não escolher nenhuma", () => {
    expect(render("default")).toBe(render());
  });

  it("compacta tem 12 px de lado, 10 px abaixo de 1400 px, e a primeira coluna fica em 16 px", () => {
    const html = render("compact");
    expect(html).toContain("px-3");
    expect(html).toContain("max-[1399px]:px-2.5");
    expect(html).toContain("first:pl-4");
    expect(html).not.toContain("px-4");
  });

  it("a densidade chega ao cabeçalho e à célula pelo contexto, sem prop em cada uma", () => {
    const html = render("compact");
    expect(html.match(/px-3/g)).toHaveLength(4);
  });
});

describe("Table scrollable", () => {
  const html = (scrollable?: boolean) =>
    renderToStaticMarkup(
      <Table {...(scrollable === undefined ? {} : { scrollable })}>
        <TableBody>
          <TableRow>
            <TableCell>PETR4</TableCell>
          </TableRow>
        </TableBody>
      </Table>,
    );

  it("por padrão a tabela rola na horizontal quando passa da largura do pai", () => {
    expect(html()).toContain("overflow-x-auto");
  });

  it("sem rolagem, o que passa da borda é cortado e a barra não aparece", () => {
    const withoutScroll = html(false);
    expect(withoutScroll).toContain("overflow-x-clip");
    expect(withoutScroll).not.toContain("overflow-x-auto");
  });
});
