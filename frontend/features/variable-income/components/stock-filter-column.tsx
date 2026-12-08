import { useId, type ReactNode } from "react";
import { AssetOriginFlag } from "@/shared/components/asset-origin-flag";
import { OptionSelect, type SelectOption } from "@/shared/components/option-select";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Checkbox } from "@/shared/components/ui/checkbox";
import { Switch } from "@/shared/components/ui/switch";
import { ToggleGroup, ToggleGroupItem, ToggleGroupItemCount } from "@/shared/components/ui/toggle-group";
import { ASSET_CLASS_LABELS } from "@/shared/lib/asset-class";
import { ASSET_ORIGIN_LABELS } from "@/shared/lib/asset-origin";
import type { AssetClass, AssetOrigin, MarketQuote } from "@/types";
import { ALL_SECTORS, NO_SECTOR, assetClassCounts, originCounts, type StockFilters } from "../lib/stock-filters";

const COLUMN = "grid w-[220px] shrink-0 content-start gap-5 border-r border-border bg-subtle p-4";
const COUNT = "ml-auto font-mono text-xs text-muted-foreground tabular-nums";

function FilterGroup({ title, titleId, children }: { title: string; titleId: string; children: ReactNode }) {
  return (
    <div className="grid gap-1">
      <span id={titleId} className="px-1 pb-1 text-xs font-semibold text-muted-foreground">
        {title}
      </span>
      {children}
    </div>
  );
}

type StockFilterColumnProps = {
  /** A base inteira da partida: as contagens não reagem aos filtros */
  quotes: MarketQuote[];
  heldCount: number;
  filters: StockFilters;
  onChange: (filters: StockFilters) => void;
};

/** Coluna de filtros ao lado da lista de ações. */
export function StockFilterColumn({ quotes, heldCount, filters, onChange }: StockFilterColumnProps) {
  const id = useId();
  // Com uma origem só, marcá-la não muda a lista: o grupo some
  const origins = originCounts(quotes);
  const sectors = [...new Set(quotes.map((q) => q.sector).filter((s): s is string => !!s))].sort();
  const withoutSector = quotes.filter((q) => !q.sector).length;
  // A lista mostra a contagem de cada setor; "Sem setor" fecha a lista
  const sectorItems: SelectOption[] = [
    { value: ALL_SECTORS, label: "Todos os setores", count: quotes.length },
    ...sectors.map((s, index) => ({
      value: s,
      label: s,
      count: quotes.filter((q) => q.sector === s).length,
      dividerBefore: index === 0,
    })),
    ...(withoutSector > 0 ? [{ value: NO_SECTOR, label: "Sem setor", count: withoutSector, dividerBefore: true }] : []),
  ];

  const toggleOrigin = (origin: AssetOrigin, checked: boolean) =>
    onChange({
      ...filters,
      origins: checked ? [...filters.origins, origin] : filters.origins.filter((o) => o !== origin),
    });

  return (
    <aside aria-label="Filtros" className={COLUMN}>
      {/* Na carteira */}
      <label className="flex h-10 cursor-pointer items-center gap-2 rounded-lg border border-input bg-card px-3 text-sm font-medium">
        <Switch checked={filters.onlyHeld} onCheckedChange={(onlyHeld) => onChange({ ...filters, onlyHeld })} />
        Na carteira
        <span className={COUNT}>{heldCount}</span>
      </label>

      {/* Tipo */}
      <FilterGroup title="Tipo" titleId={`${id}-type`}>
        <ToggleGroup
          variant="list"
          size="list"
          orientation="vertical"
          className="w-full"
          aria-labelledby={`${id}-type`}
          value={[filters.assetClass]}
          onValueChange={(values) => values[0] && onChange({ ...filters, assetClass: values[0] as "ALL" | AssetClass })}
        >
          <ToggleGroupItem value="ALL">
            Todos
            <ToggleGroupItemCount>{quotes.length}</ToggleGroupItemCount>
          </ToggleGroupItem>
          {assetClassCounts(quotes).map(({ value, count }) => (
            <ToggleGroupItem key={value} value={value}>
              {ASSET_CLASS_LABELS[value]}
              <ToggleGroupItemCount>{count}</ToggleGroupItemCount>
            </ToggleGroupItem>
          ))}
        </ToggleGroup>
      </FilterGroup>

      {/* Origem */}
      {origins.length > 1 && (
        <FilterGroup title="Origem" titleId={`${id}-origin`}>
          <div role="group" aria-labelledby={`${id}-origin`} className="grid gap-1">
            {origins.map(({ value, count }) => (
              <label
                key={value}
                className="flex h-9 cursor-pointer items-center gap-2 rounded-lg px-3 text-[13px] font-medium text-faint-foreground hover:bg-muted hover:text-foreground"
              >
                <Checkbox
                  checked={filters.origins.includes(value)}
                  onCheckedChange={(checked) => toggleOrigin(value, checked)}
                />
                <AssetOriginFlag origin={value} />
                {ASSET_ORIGIN_LABELS[value]}
                <span className={COUNT}>{count}</span>
              </label>
            ))}
          </div>
        </FilterGroup>
      )}

      {/* Setor */}
      <FilterGroup title="Setor" titleId={`${id}-sector`}>
        <OptionSelect
          options={sectorItems}
          value={filters.sector}
          onChange={(sector) => onChange({ ...filters, sector })}
          disabled={sectorItems.length === 1}
          highlighted={filters.sector !== ALL_SECTORS}
          searchPlaceholder="Buscar setor"
          aria-label="Filtrar por setor"
          className="w-full"
        />
      </FilterGroup>
    </aside>
  );
}

/** A coluna no formato dela, enquanto a base carrega. */
export function StockFilterColumnSkeleton() {
  return (
    <aside aria-label="Filtros" aria-busy="true" className={COLUMN}>
      {/* Na carteira */}
      <Skeleton className="h-10" />
      {/* Grupos de filtro */}
      {[3, 2, 1].map((rows, group) => (
        <div key={group} className="grid gap-2">
          <Skeleton className="h-4 w-12" />
          {Array.from({ length: rows }, (_, row) => (
            <Skeleton key={row} className="h-9" />
          ))}
        </div>
      ))}
    </aside>
  );
}
