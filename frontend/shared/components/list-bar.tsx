import type { ReactNode } from "react";
import { Search } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { InputGroup, InputGroupAddon, InputGroupInput } from "@/shared/components/ui/input-group";

type ListBarProps = {
  search: string;
  onSearchChange: (search: string) => void;
  placeholder: string;
  /** Quantos itens a lista mostra */
  summary: ReactNode;
  /** Quantos filtros estão ligados; com algum, o resumo ganha "Limpar filtros" */
  activeFilterCount: number;
  onClearFilters: () => void;
};

/** Faixa acima de uma tabela filtrada: a busca e o resumo do que a lista mostra. */
export function ListBar({
  search,
  onSearchChange,
  placeholder,
  summary,
  activeFilterCount,
  onClearFilters,
}: ListBarProps) {
  return (
    <div className="flex flex-wrap items-center gap-x-4 gap-y-2 px-5">
      <InputGroup size="lg" className="max-w-[420px] min-w-48 flex-1">
        <InputGroupAddon>
          <Search />
        </InputGroupAddon>
        <InputGroupInput value={search} onChange={(e) => onSearchChange(e.target.value)} placeholder={placeholder} />
      </InputGroup>
      <div className="ml-auto flex items-center gap-3 text-[13px] text-muted-foreground">
        <span>{summary}</span>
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
