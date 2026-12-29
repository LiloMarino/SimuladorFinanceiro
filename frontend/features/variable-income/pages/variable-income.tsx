import { useState } from "react";
import { Button } from "@/shared/components/ui/button";
import { Card } from "@/shared/components/ui/card";
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyTitle } from "@/shared/components/ui/empty";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { ErrorState } from "@/shared/components/error-state";
import { ListBar } from "@/shared/components/list-bar";
import { usePortfolio } from "@/shared/hooks/queries/usePortfolio";
import { useVariableIncomeStocks } from "@/shared/hooks/queries/useVariableIncomeStocks";
import { MarketTable } from "../components/market-table";
import { StockFilterColumn, StockFilterColumnSkeleton } from "../components/stock-filter-column";
import { useHousePicks } from "../hooks/queries/useHousePicks";
import { NO_FILTERS, activeFilterCount, applyStockFilters, type StockFilters } from "../lib/stock-filters";
import type { HousePick } from "@/types";

const NO_HOUSE_PICKS: ReadonlyMap<string, HousePick["side"]> = new Map();

export default function VariableIncomePage() {
  const { data: quotes, isLoading, error, refetch } = useVariableIncomeStocks();
  const { data: portfolio } = usePortfolio({ activeAccount: true });
  const { data: housePicks = NO_HOUSE_PICKS } = useHousePicks();
  const [filters, setFilters] = useState<StockFilters>(NO_FILTERS);

  const holdings = new Map((portfolio?.variable_income ?? []).map((p) => [p.ticker, p.size]));
  const all = quotes ?? [];
  const heldCount = all.filter((q) => holdings.has(q.ticker)).length;
  const visible = applyStockFilters(all, filters, holdings);
  const clearFilters = () => setFilters(NO_FILTERS);
  const term = filters.search.trim();

  // Sem dado, com erro ou sem resultado: a tabela fica com o cabeçalho e a mensagem ocupa uma linha
  const message = error ? (
    <ErrorState
      title="Não deu pra carregar os ativos"
      description="A partida continua; tente de novo."
      error={error}
      onRetry={() => void refetch()}
    />
  ) : all.length === 0 ? (
    <Empty>
      <EmptyHeader>
        <EmptyTitle>Nenhum ativo na base</EmptyTitle>
        <EmptyDescription>
          O host ou um jogador promovido importa ações na Central de dados, fora da partida.
        </EmptyDescription>
      </EmptyHeader>
    </Empty>
  ) : visible.length === 0 ? (
    <Empty>
      <EmptyHeader>
        <EmptyTitle>{term ? `Nada com “${term}”` : "Nenhum ativo com esse filtro"}</EmptyTitle>
      </EmptyHeader>
      <EmptyContent>
        <Button variant="link" size="sm" onClick={clearFilters}>
          Limpar filtros
        </Button>
      </EmptyContent>
    </Empty>
  ) : null;

  const renderBody = () => {
    if (isLoading) {
      return (
        <div className="grid gap-4 px-5">
          {Array.from({ length: 6 }, (_, i) => (
            <Skeleton key={i} className="h-10" />
          ))}
        </div>
      );
    }
    return <MarketTable quotes={visible} holdings={holdings} housePicks={housePicks} message={message} />;
  };

  return (
    <Card size="flush" className="overflow-hidden">
      <div className="flex">
        {/* Coluna de filtros */}
        {isLoading ? (
          <StockFilterColumnSkeleton />
        ) : (
          <StockFilterColumn quotes={all} heldCount={heldCount} filters={filters} onChange={setFilters} />
        )}
        {/* Busca e lista */}
        <div className="grid min-w-0 flex-1 content-start gap-4 pt-5">
          <ListBar
            search={filters.search}
            onSearchChange={(search) => setFilters({ ...filters, search })}
            placeholder="Buscar ticker ou nome"
            summary={
              <>
                <strong className="font-semibold text-foreground">{visible.length}</strong> de {all.length} ativos
              </>
            }
            activeFilterCount={activeFilterCount(filters)}
            onClearFilters={clearFilters}
          />
          {renderBody()}
        </div>
      </div>
    </Card>
  );
}
