import { matchesQuery } from "@/shared/lib/option-select";
import type { SeriesCoverage } from "@/types";

/** A busca olha o código, o nome e o setor da série, sem distinguir caixa nem acento. */
export function searchSeries(series: readonly SeriesCoverage[], query: string): SeriesCoverage[] {
  return series.filter((item) =>
    matchesQuery(
      {
        label: item.key,
        description: item.name,
        searchText: item.segment ? `${item.segment.sector} ${item.segment.segment}` : undefined,
      },
      query,
    ),
  );
}
