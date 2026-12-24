import { Search } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { InputGroup, InputGroupAddon, InputGroupInput } from "@/shared/components/ui/input-group";

type StockListBarProps = {
  search: string;
  onSearchChange: (search: string) => void;
  /** Quantos ativos passam pelos filtros e quantos a base tem */
  visibleCount: number;
  totalCount: number;
  /** Quantos filtros estão ligados; com algum, o resumo ganha "Limpar filtros" */
  activeFilterCount: number;
  onClearFilters: () => void;
};

/** Faixa acima da tabela: a busca e o resumo do que a lista mostra. */
export function StockListBar({
  search,
  onSearchChange,
  visibleCount,
  totalCount,
  activeFilterCount,
  onClearFilters,
}: StockListBarProps) {
  return (
    <div className="flex flex-wrap items-center gap-x-4 gap-y-2 px-5">
      <InputGroup size="lg" className="max-w-[420px] min-w-48 flex-1">
        <InputGroupAddon>
          <Search />
        </InputGroupAddon>
        <InputGroupInput
          value={search}
          onChange={(e) => onSearchChange(e.target.value)}
          placeholder="Buscar ticker ou nome"
        />
      </InputGroup>
      <div className="ml-auto flex items-center gap-3 text-[13px] text-muted-foreground">
        <span>
          <strong className="font-semibold text-foreground">{visibleCount}</strong> de {totalCount} ativos
        </span>
        {activeFilterCount > 0 && (
          <Button variant="link" size="sm" data-guided-target="clear-filters" onClick={onClearFilters}>
            Limpar filtros
            <Badge variant="info" size="count">
              {activeFilterCount}
            </Badge>
          </Button>
        )}
      </div>
    </div>
  );
}
