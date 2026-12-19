import { useMemo } from "react";
import { Navigate, Link, useSearchParams } from "react-router-dom";
import { History } from "lucide-react";
import { ErrorState } from "@/shared/components/error-state";
import { Button } from "@/shared/components/ui/button";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { useBotStrategies } from "@/shared/hooks/queries/useBotStrategies";
import { useBotTickers } from "@/shared/hooks/queries/useBotTickers";
import type { BacktestSetup, MonteCarloSetup } from "@/types";
import { BacktestForm } from "../components/backtest-form";
import { useBacktestSetup } from "../hooks/queries/useBacktestSetup";
import { useMonteCarloSetup } from "../hooks/queries/useMonteCarloSetup";
import { useMonteCarloStatus } from "../hooks/queries/useMonteCarloStatus";
import { formValues, setupStartDate, type BacktestMode } from "../lib/form";

const backToLobby = (
  <Button variant="outline" nativeButton={false} render={<Link to="/lobby" />}>
    Voltar ao lobby
  </Button>
);

/** Novo backtest: o período, o dinheiro e as estratégias que jogam o mesmo mercado sem esperar. */
export default function BacktestNewPage() {
  const [params] = useSearchParams();
  const fromParam = Number(params.get("from"));
  const from = Number.isInteger(fromParam) && fromParam > 0 ? fromParam : undefined;
  const mode: BacktestMode = params.get("modo") === "futuros" ? "futures" : "period";
  // O `from` é o número de um backtest salvo no modo período e o de uma rodada salva no modo futuros
  const { data: setup, error, refetch } = useBacktestSetup(mode === "period" ? from : undefined);
  const {
    data: futures,
    error: futuresError,
    refetch: refetchFutures,
  } = useMonteCarloSetup(mode === "futures" ? from : undefined);
  const { data: round } = useMonteCarloStatus();

  // A rodada de futuros que corre ocupa a tela de configuração
  if (round?.progress) return <Navigate to="/backtest/futures/running" replace />;

  return (
    <div className="grid gap-5">
      {/* Cabeçalho */}
      <div className="flex items-end justify-between gap-4">
        <div className="grid gap-1">
          <h1 className="text-2xl font-bold">Novo backtest</h1>
          <p className="text-sm text-muted-foreground">
            Escolha o que rodar, o dinheiro e as estratégias. Todas jogam o mesmo mercado, dia a dia, sem esperar.
          </p>
        </div>
        <Button variant="outline" nativeButton={false} render={<Link to="/backtest/futures" />}>
          <History />
          Rodadas de futuros salvas
        </Button>
      </div>

      {(error ?? futuresError) && !(setup && futures) ? (
        <ErrorState
          title="Não conseguimos preparar o backtest"
          description="Só o host roda backtest, e o servidor precisa responder para mostrar até onde há mercado."
          error={error ?? futuresError}
          onRetry={() => {
            void refetch();
            void refetchFutures();
          }}
        />
      ) : setup && futures ? (
        <WithStrategies setup={setup} futures={futures} mode={mode} />
      ) : (
        <FormSkeleton />
      )}
    </div>
  );
}

/** Resolve as estratégias na data de início da configuração e as ações que elas podem operar: o formulário só monta com elas prontas. */
function WithStrategies({
  setup,
  futures,
  mode,
}: {
  setup: BacktestSetup;
  futures: MonteCarloSetup;
  mode: BacktestMode;
}) {
  const startDate = setupStartDate(setup);
  const {
    data: strategies,
    error: strategiesError,
    refetch: refetchStrategies,
  } = useBotStrategies(startDate, {
    fundsEnabled: false,
    governmentEnabled: false,
  });
  const { data: tickers, error: tickersError, refetch: refetchTickers } = useBotTickers();
  const values = useMemo(
    () => (strategies ? formValues(setup, strategies, futures, mode) : null),
    [setup, strategies, futures, mode],
  );
  const error = strategiesError ?? tickersError;

  if (error && !(strategies && tickers)) {
    return (
      <ErrorState
        title="Não deu para carregar as estratégias"
        description="Sem a lista, não dá para escolher o que o backtest roda."
        error={error}
        onRetry={() => {
          void refetchStrategies();
          void refetchTickers();
        }}
      >
        {backToLobby}
      </ErrorState>
    );
  }
  if (!strategies || !tickers || !values) return <FormSkeleton />;

  return (
    <BacktestForm
      setup={setup}
      futures={futures}
      strategies={strategies}
      tickerOptions={tickers}
      values={values}
      startDate={startDate}
    />
  );
}

function FormSkeleton() {
  return (
    <div className="grid grid-cols-[360px_minmax(0,1fr)] gap-5" aria-busy="true" aria-label="Carregando o backtest">
      <div className="grid gap-3.5 rounded-xl border bg-card p-5">
        <Skeleton className="h-3.5 w-2/5" />
        <Skeleton className="h-10" />
        <div className="grid grid-cols-2 gap-2.5">
          <Skeleton className="h-10" />
          <Skeleton className="h-10" />
        </div>
        <Skeleton className="h-7" />
        <div className="grid grid-cols-2 gap-2.5">
          <Skeleton className="h-10" />
          <Skeleton className="h-10" />
        </div>
      </div>
      <div className="grid content-start gap-3 rounded-xl border bg-card p-5">
        {Array.from({ length: 3 }, (_, i) => (
          <div key={i} className="flex items-center gap-3 rounded-[10px] border p-2.5">
            <Skeleton circle className="size-9" />
            <div className="grid flex-1 gap-1.5">
              <Skeleton className="h-3 w-1/2" />
              <Skeleton className="h-2.5 w-4/5" />
            </div>
          </div>
        ))}
        <p className="text-xs text-muted-foreground">
          O formulário vem preenchido com a última configuração usada; as estratégias e os parâmetros chegam junto.
        </p>
      </div>
    </div>
  );
}
