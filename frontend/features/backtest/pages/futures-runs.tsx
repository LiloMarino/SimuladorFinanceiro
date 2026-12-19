import { Link, useSearchParams } from "react-router-dom";
import { Plus } from "lucide-react";
import { ErrorState } from "@/shared/components/error-state";
import { Button } from "@/shared/components/ui/button";
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyTitle } from "@/shared/components/ui/empty";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { RunCard } from "../components/run-card";
import { useDeleteMonteCarloRun } from "../hooks/mutations/useDeleteMonteCarloRun";
import { useMonteCarloRuns } from "../hooks/queries/useMonteCarloRuns";

/** As rodadas de muitos futuros salvas: para rever, comparar e apagar. */
export default function FuturesRunsPage() {
  const { data: runs, error, refetch } = useMonteCarloRuns();
  const remove = useDeleteMonteCarloRun();
  // A rodada que acabou de terminar chega com o consolidado aberto
  const [params] = useSearchParams();
  const openRun = Number(params.get("aberta"));

  return (
    <div className="grid gap-5">
      {/* Cabeçalho */}
      <div className="flex items-end justify-between gap-4">
        <div className="grid gap-1">
          <h1 className="text-2xl font-bold">Rodadas de futuros salvas</h1>
          <p className="text-sm text-muted-foreground">
            Cada rodada guarda a configuração e o consolidado por estratégia, contra o 100% CDI.
          </p>
        </div>
        <Button nativeButton={false} render={<Link to="/backtest/new?modo=futuros" />}>
          <Plus />
          Nova rodada
        </Button>
      </div>

      {error && !runs ? (
        <ErrorState
          title="Não conseguimos abrir as rodadas salvas"
          description="Só o host vê as rodadas, e o servidor precisa responder."
          error={error}
          onRetry={() => void refetch()}
        />
      ) : !runs ? (
        <div className="grid gap-3" aria-busy="true" aria-label="Carregando as rodadas">
          <Skeleton className="h-28" />
          <Skeleton className="h-28" />
        </div>
      ) : runs.length === 0 ? (
        <Empty variant="dashed">
          <EmptyHeader>
            <EmptyTitle>Nenhuma rodada salva</EmptyTitle>
            <EmptyDescription>Uma rodada só é guardada quando termina, com todos os futuros prontos.</EmptyDescription>
          </EmptyHeader>
          <EmptyContent className="flex-row justify-center">
            <Button size="sm" nativeButton={false} render={<Link to="/backtest/new?modo=futuros" />}>
              <Plus />
              Rodar a primeira
            </Button>
          </EmptyContent>
        </Empty>
      ) : (
        <div className="grid gap-4">
          {runs.map((run) => (
            <RunCard
              key={run.id}
              run={run}
              defaultOpen={run.id === openRun}
              deleting={remove.isPending && remove.variables === run.id}
              onDelete={() => remove.mutate(run.id)}
            />
          ))}
        </div>
      )}
    </div>
  );
}
