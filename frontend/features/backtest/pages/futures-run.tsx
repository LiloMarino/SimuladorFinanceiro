import { Link, useNavigate, useParams } from "react-router-dom";
import { ArrowLeft, Trash2 } from "lucide-react";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { DeleteRunDialog } from "../components/delete-run-dialog";
import { runFacts } from "../components/run-facts";
import { RunTable } from "../components/run-table";
import { useDeleteMonteCarloRun } from "../hooks/mutations/useDeleteMonteCarloRun";
import { useMonteCarloRun } from "../hooks/queries/useMonteCarloRuns";

/** O consolidado de uma rodada salva. */
export default function FuturesRunPage() {
  const { runId } = useParams();
  const navigate = useNavigate();
  const { data: run, error } = useMonteCarloRun(Number(runId));
  const remove = useDeleteMonteCarloRun();

  return (
    <div className="grid gap-5">
      {/* Cabeçalho */}
      <div className="flex items-end justify-between gap-4">
        <div className="grid gap-1">
          <Button
            variant="ghost"
            size="sm"
            className="-ml-2 w-fit"
            nativeButton={false}
            render={<Link to="/backtest/futures" />}
          >
            <ArrowLeft />
            Rodadas salvas
          </Button>
          {run ? (
            <>
              <h1 className="text-2xl font-bold">{run.name}</h1>
              <p className="text-sm text-muted-foreground">{runFacts(run)}</p>
            </>
          ) : (
            <Skeleton className="h-9 w-64" />
          )}
        </div>
        {run && (
          <DeleteRunDialog
            run={run}
            pending={remove.isPending}
            onDelete={() =>
              remove.mutate(run.id, { onSuccess: () => void navigate("/backtest/futures", { replace: true }) })
            }
          >
            <Trash2 />
            Apagar
          </DeleteRunDialog>
        )}
      </div>

      {/* Consolidado */}
      {run ? (
        <Card>
          <CardContent>
            <RunTable summary={run.summary} futureCount={run.future_count} />
          </CardContent>
        </Card>
      ) : error ? (
        <p className="text-sm text-muted-foreground">Essa rodada não existe mais ou o servidor não respondeu.</p>
      ) : (
        <Skeleton className="h-64" />
      )}
    </div>
  );
}
