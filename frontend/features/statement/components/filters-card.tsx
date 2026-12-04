import { Button } from "@/shared/components/ui/button";
import { Card } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import type { StatementDirection, StatementFacets } from "@/types";
import { isFiltering, NO_FILTERS, type StatementFilters } from "../lib/statement-filters";
import { AssetFilter } from "./asset-filter";
import { FilterBlock } from "./filter-block";
import { PeriodFilter } from "./period-filter";
import { TypeFilter } from "./type-filter";

type FiltersCardProps = {
  filters: StatementFilters;
  /** As contagens da carteira; sem elas a coluna mostra o esqueleto */
  facets: StatementFacets | undefined;
  onChange: (filters: StatementFilters) => void;
};

const DIRECTIONS: { value: StatementDirection; label: string }[] = [
  { value: "all", label: "Tudo" },
  { value: "in", label: "Entradas" },
  { value: "out", label: "Saídas" },
];

/** A coluna de filtros: período, entrou ou saiu, tipo e ativo, cada um com o seu "limpar". */
export function FiltersCard({ filters, facets, onChange }: FiltersCardProps) {
  return (
    <Card size="flush" className="sticky top-4 self-start">
      {facets ? (
        <PeriodFilter filters={filters} range={facets} onChange={(period) => onChange({ ...filters, ...period })} />
      ) : (
        <FilterSkeleton />
      )}

      {/* Entrou ou saiu */}
      <FilterBlock title="Entrou ou saiu">
        <ToggleGroup
          variant="segmented"
          aria-label="Entrou ou saiu"
          className="w-full"
          value={[filters.direction]}
          onValueChange={(values) => values[0] && onChange({ ...filters, direction: values[0] as StatementDirection })}
        >
          {DIRECTIONS.map((option) => (
            <ToggleGroupItem key={option.value} value={option.value} className="flex-1">
              {option.label}
            </ToggleGroupItem>
          ))}
        </ToggleGroup>
      </FilterBlock>

      {facets && (
        <>
          <TypeFilter
            selected={filters.types}
            counts={facets.types}
            onChange={(types) => onChange({ ...filters, types })}
          />
          <AssetFilter
            tickers={filters.tickers}
            withoutAsset={filters.withoutAsset}
            facets={facets}
            onChange={(assets) => onChange({ ...filters, ...assets })}
          />
        </>
      )}

      {/* Limpar tudo */}
      <Button
        type="button"
        variant="link"
        size="sm"
        className="my-1 w-full"
        disabled={!isFiltering(filters)}
        onClick={() => onChange(NO_FILTERS)}
      >
        Limpar todos os filtros
      </Button>
    </Card>
  );
}

function FilterSkeleton() {
  return (
    <div className="grid gap-2 border-b border-border px-4 py-3">
      <Skeleton className="h-4 w-16" />
      <Skeleton className="h-9 w-full" />
    </div>
  );
}
