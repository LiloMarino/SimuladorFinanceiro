import { Info } from "lucide-react";
import { Navigate, useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Progress } from "@/shared/components/ui/progress";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { CancelRoundDialog } from "../components/cancel-round-dialog";
import { RunTable } from "../components/run-table";
import { useCancelMonteCarlo } from "../hooks/mutations/useCancelMonteCarlo";
import { useMonteCarloStatus } from "../hooks/queries/useMonteCarloStatus";
import { displayElapsed, displayRoundLeft, displayYears } from "../lib/futures";

const FORM_PATH = "/backtest/new?modo=futuros";
const RUNS_PATH = "/backtest/futures";

/** A rodada de muitos futuros rodando: em qual futuro está, quanto já levou e quanto falta. */
export default function FuturesRunningPage() {
  const navigate = useNavigate();
  const { data: status, isPending } = useMonteCarloStatus();
  const cancel = useCancelMonteCarlo();

  // O fim chega para todos: concluída abre a lista com o consolidado dela à vista; cancelada e com erro voltam à configuração preenchida
  useRealtime("monte_carlo_ended", (event) => {
    if (event.reason === "completed" && event.run_id !== null) {
      void navigate(`${RUNS_PATH}?aberta=${event.run_id}`, { replace: true });
      return;
    }
    if (event.reason === "cancelled")
      toast.info("Rodada cancelada. Nada foi salvo e a configuração continua no formulário.");
    else toast.error("A rodada parou", { description: event.message ?? "O servidor não disse o motivo." });
    void navigate(FORM_PATH, { replace: true });
  });

  if (isPending || !status) return <RunningSkeleton />;
  // Sem rodada em andamento não há o que mostrar aqui
  if (!status.progress) return <Navigate to={FORM_PATH} replace />;

  const { progress, participants } = status;
  // Toda linha do parcial conta os mesmos futuros prontos: a primeira dá o tamanho da amostra
  const partial = progress.partial ?? [];
  const sampleSize = partial[0]?.futures ?? 0;
  const percent = progress.future_count > 0 ? (progress.done_futures / progress.future_count) * 100 : 0;
  const current = Math.min(progress.done_futures + 1, progress.future_count);

  return (
    <div className="grid gap-5">
      {/* Cabeçalho */}
      <div className="flex items-end justify-between gap-4">
        <div className="grid gap-1">
          <h1 className="text-2xl font-bold">{progress.name}</h1>
          <p className="text-sm text-muted-foreground">
            Rodando · {progress.future_count} futuros {progress.new_futures ? "novos" : "padrão"} de{" "}
            {displayYears(progress.years)} · {participants.length}{" "}
            {participants.length === 1 ? "estratégia" : "estratégias"} e o 100% CDI
          </p>
        </div>
        <CancelRoundDialog progress={progress} pending={cancel.isPending} onCancel={() => cancel.mutate(undefined)} />
      </div>

      {/* Andamento */}
      <Card>
        <CardContent>
          <div className="grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-6">
            <div className="grid gap-0.5">
              <span className="text-xs font-semibold tracking-[.06em] text-faint-foreground uppercase">Rodando</span>
              <span className="font-mono text-[28px] leading-tight font-semibold">
                Futuro {current} de {progress.future_count}
              </span>
            </div>

            <Progress value={percent} size="lg" aria-label="Andamento da rodada de futuros" />

            <div className="grid gap-0.5 text-right">
              <span className="font-mono text-xl font-semibold">{Math.floor(percent)}%</span>
              <span className="text-xs text-muted-foreground">
                {progress.done_futures} prontos · levou {displayElapsed(progress.elapsed_seconds)} ·{" "}
                {displayRoundLeft(progress.seconds_left)}
              </span>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Parcial */}
      <Card>
        {sampleSize > 0 ? (
          <>
            <CardHeader>
              <CardTitle>
                Parcial: {sampleSize} de {progress.future_count} futuros
              </CardTitle>
              <CardDescription>Os números mudam até o último futuro ficar pronto.</CardDescription>
            </CardHeader>
            <CardContent>
              <RunTable summary={partial} futureCount={sampleSize} />
            </CardContent>
          </>
        ) : (
          <CardContent>
            <p className="text-sm text-muted-foreground">
              O parcial aparece quando os primeiros futuros ficarem prontos.
            </p>
          </CardContent>
        )}
      </Card>

      {/* A sala espera */}
      <div className="flex items-center gap-3 rounded-xl bg-sidebar px-4 py-3 text-[13px] text-sidebar-foreground">
        <Info className="size-4 shrink-0 text-sidebar-primary" />
        <span>
          <b className="text-white">A sala está esperando.</b> Ninguém inicia partida até a rodada terminar, e cancelar
          não guarda o resultado.
        </span>
      </div>
    </div>
  );
}

function RunningSkeleton() {
  return (
    <div className="grid gap-5" aria-busy="true" aria-label="Carregando a rodada">
      <Skeleton className="h-9 w-1/3" />
      <Skeleton className="h-20" />
    </div>
  );
}
