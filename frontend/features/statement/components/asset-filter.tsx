import { useState } from "react";
import { Button } from "@/shared/components/ui/button";
import { Checkbox } from "@/shared/components/ui/checkbox";
import { Input } from "@/shared/components/ui/input";
import type { StatementFacets } from "@/types";
import { FilterBlock } from "./filter-block";

type AssetFilterProps = {
  tickers: string[];
  withoutAsset: boolean;
  facets: Pick<StatementFacets, "assets" | "without_asset">;
  onChange: (assets: { tickers: string[]; withoutAsset: boolean }) => void;
};

/** Ativos mostrados antes do "Mostrar mais" */
const VISIBLE_ASSETS = 8;

const NO_ASSET_LABEL = "Sem ativo";

type AssetRowProps = { label: string; count: number; checked: boolean; onToggle: () => void };

function AssetRow({ label, count, checked, onToggle }: AssetRowProps) {
  return (
    <label className="flex cursor-pointer items-center gap-2 py-1 text-[13px]">
      <Checkbox checked={checked} onCheckedChange={onToggle} />
      <span className="min-w-0 flex-1 font-medium">{label}</span>
      <span className="font-mono text-xs text-muted-foreground tabular-nums">{count}</span>
    </label>
  );
}

/** Os ativos com busca; "Sem ativo" reúne o que não tem papel (salário, renda fixa, imposto). */
export function AssetFilter({ tickers, withoutAsset, facets, onChange }: AssetFilterProps) {
  const [query, setQuery] = useState("");
  const [showAll, setShowAll] = useState(false);
  const typed = query.trim().toUpperCase();
  const matching = facets.assets.filter((asset) => asset.ticker.includes(typed));
  const shown = typed || showAll ? matching : matching.slice(0, VISIBLE_ASSETS);
  const hidden = matching.length - shown.length;
  const showNoAsset = facets.without_asset > 0 && NO_ASSET_LABEL.toUpperCase().includes(typed);

  const toggleTicker = (ticker: string) =>
    onChange({
      tickers: tickers.includes(ticker) ? tickers.filter((chosen) => chosen !== ticker) : [...tickers, ticker],
      withoutAsset,
    });

  return (
    <FilterBlock
      title="Ativo"
      active={tickers.length > 0 || withoutAsset}
      onClear={() => onChange({ tickers: [], withoutAsset: false })}
    >
      <Input
        fieldSize="sm"
        value={query}
        placeholder="Buscar ticker ou código…"
        aria-label="Buscar ativo"
        onChange={(event) => setQuery(event.target.value)}
      />
      <div>
        {shown.map((asset) => (
          <AssetRow
            key={asset.ticker}
            label={asset.ticker}
            count={asset.count}
            checked={tickers.includes(asset.ticker)}
            onToggle={() => toggleTicker(asset.ticker)}
          />
        ))}
        {showNoAsset && (
          <AssetRow
            label={NO_ASSET_LABEL}
            count={facets.without_asset}
            checked={withoutAsset}
            onToggle={() => onChange({ tickers, withoutAsset: !withoutAsset })}
          />
        )}
        {matching.length === 0 && !showNoAsset && (
          <p className="py-1 text-[13px] text-muted-foreground">Nenhum ativo encontrado.</p>
        )}
        {hidden > 0 && (
          <Button type="button" variant="link" size="sm" onClick={() => setShowAll(true)}>
            Mostrar mais {hidden}
          </Button>
        )}
      </div>
    </FilterBlock>
  );
}
