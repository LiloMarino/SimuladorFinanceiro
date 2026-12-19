import { describe, expect, it } from "vitest";
import type { SeriesCoverage } from "@/types";
import { searchSeries } from "./search-series";

const series = (key: string, name: string, sector?: string): SeriesCoverage =>
  ({ key, name, segment: sector ? { sector, segment: "Segmento" } : null }) as SeriesCoverage;

const list = [
  series("PETR4", "Petróleo Brasileiro S.A.", "Energia"),
  series("VALE3", "Vale S.A.", "Mineração"),
  series("ITSA4", "Itaúsa S.A.", "Financeiro"),
];

const keys = (query: string) => searchSeries(list, query).map((item) => item.key);

describe("busca de ativos", () => {
  it("filtra pelo código, sem distinguir caixa", () => {
    expect(keys("petr")).toEqual(["PETR4"]);
  });

  it("filtra pelo nome, sem distinguir acento", () => {
    expect(keys("itausa")).toEqual(["ITSA4"]);
    expect(keys("petroleo")).toEqual(["PETR4"]);
  });

  it("filtra pelo setor", () => {
    expect(keys("mineracao")).toEqual(["VALE3"]);
  });

  it("devolve todos para a busca em branco e nenhum para o que não existe", () => {
    expect(keys("  ")).toHaveLength(3);
    expect(keys("xyz")).toEqual([]);
  });
});
