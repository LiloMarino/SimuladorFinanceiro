import { useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { ErrorState } from "@/shared/components/error-state";
import { Card } from "@/shared/components/ui/card";
import { Spinner } from "@/shared/components/ui/spinner";
import { useLoadMoreOnVisible } from "@/shared/hooks/useLoadMoreOnVisible";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { useSimulation } from "@/shared/hooks/useSimulation";
import { queryKeys } from "@/shared/lib/queryKeys";
import { FiltersCard } from "../components/filters-card";
import { NewEntriesBar } from "../components/new-entries-bar";
import { StatementSummary } from "../components/statement-summary";
import { StatementTable } from "../components/statement-table";
import { useStatement } from "../hooks/queries/useStatement";
import { useStatementFacets } from "../hooks/queries/useStatementFacets";
import { useStatementSummary } from "../hooks/queries/useStatementSummary";
import { isFiltering, NO_FILTERS, type StatementFilters } from "../lib/statement-filters";

export default function StatementPage() {
  usePageLabel("Extrato");
  const queryClient = useQueryClient();
  const { simulation } = useSimulation();
  const simulationId = simulation?.simulation?.id ?? 0;
  const [filters, setFilters] = useState<StatementFilters>(NO_FILTERS);
  // Lançamentos que o servidor avisou depois da última leitura; a tela só os mostra no "Atualizar"
  const [newEntries, setNewEntries] = useState(0);

  const {
    data: pages,
    isPending,
    error,
    refetch,
    hasNextPage,
    fetchNextPage,
    isFetchingNextPage,
  } = useStatement(filters);
  const { data: summary } = useStatementSummary(filters);
  const { data: facets } = useStatementFacets();
  const sentinelRef = useLoadMoreOnVisible({
    hasNextPage,
    isFetchingNextPage,
    fetchNextPage,
    pageCount: pages?.length ?? 0,
  });

  useRealtime("statement_update", ({ count }) => setNewEntries((current) => current + count));

  const refresh = () => {
    setNewEntries(0);
    void queryClient.resetQueries({ queryKey: queryKeys.statementAll(simulationId) });
  };

  const rows = pages?.flatMap((page) => page.items) ?? [];
  const filtering = isFiltering(filters);

  return (
    <div className="grid gap-5">
      <StatementSummary summary={summary} filtering={filtering} />

      <div className="grid items-start gap-4 lg:grid-cols-[264px_minmax(0,1fr)]">
        {/* Filtros */}
        <FiltersCard filters={filters} facets={facets} onChange={setFilters} />

        {/* Listagem de lançamentos */}
        <Card size="flush">
          <NewEntriesBar count={newEntries} onRefresh={refresh} />
          {error && !pages ? (
            <div className="px-5">
              <ErrorState
                title="Não deu pra carregar o extrato"
                description="A partida continua rodando. Tente de novo."
                error={error}
                onRetry={() => void refetch()}
              />
            </div>
          ) : (
            <StatementTable rows={rows} pending={isPending} filtering={filtering} />
          )}
          {hasNextPage && (
            <div
              ref={sentinelRef}
              className="flex items-center justify-center gap-2 border-t border-muted px-5 py-3 text-[13px] text-muted-foreground"
            >
              {isFetchingNextPage && <Spinner />}
              Carregando mais lançamentos
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
