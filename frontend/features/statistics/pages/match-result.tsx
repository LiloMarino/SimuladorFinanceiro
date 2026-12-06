import { Flag } from "lucide-react";
import { Link, useParams } from "react-router-dom";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent } from "@/shared/components/ui/card";
import {
  Empty,
  EmptyContent,
  EmptyDescription,
  EmptyHeader,
  EmptyMedia,
  EmptyTitle,
} from "@/shared/components/ui/empty";
import { ErrorState } from "@/shared/components/error-state";
import { useAuth } from "@/shared/hooks/useAuth";
import type ApiError from "@/shared/lib/models/ApiError";
import { teamNameLookup } from "@/shared/lib/teams";
import type { SimulationListItem } from "@/types";
import { BacktestResultView } from "../components/backtest-result/backtest-result-view";
import { HighlightsRow, HighlightsSkeleton } from "../components/match-result/highlights-row";
import { MatchAchievements } from "../components/match-result/match-achievements";
import { MatchHero, MatchHeroSkeleton } from "../components/match-result/match-hero";
import { TeamPullers } from "../components/match-result/team-pullers";
import { StatisticsReport } from "../components/statistics-report";
import { useSavedSimulation } from "../hooks/queries/useSavedSimulation";
import { useStatisticsReport } from "@/shared/hooks/queries/useStatisticsReport";

export default function MatchResultPage() {
  const { simulationId } = useParams();
  const id = Number(simulationId);
  if (!Number.isInteger(id)) return null;

  return <ResultKind simulationId={id} />;
}

/** Backtest e partida fecham de jeitos diferentes: o tipo vem da própria partida salva. */
function ResultKind({ simulationId }: { simulationId: number }) {
  const { data: simulation, error, refetch } = useSavedSimulation(simulationId);

  // O erro vem antes do esqueleto: sem a partida não há como saber o tipo dela
  if (error && !simulation) {
    return (
      <ResultErrorCard
        title="Não conseguimos abrir a partida"
        description="A partida não respondeu. Tente de novo ou volte ao lobby."
        error={error}
        onRetry={() => void refetch()}
      />
    );
  }

  if (!simulation) {
    return (
      <div className="grid gap-5">
        <MatchHeroSkeleton />
        <HighlightsSkeleton />
      </div>
    );
  }
  if (simulation.is_backtest) {
    return <BacktestResultView simulationId={simulationId} />;
  }
  return <MatchResult simulation={simulation} />;
}

const backToLobby = (
  <Button variant="outline" nativeButton={false} render={<Link to="/lobby" />}>
    Voltar ao lobby
  </Button>
);

function ResultErrorCard({
  title,
  description,
  error,
  onRetry,
}: {
  title: string;
  description: string;
  error: ApiError;
  onRetry: () => void;
}) {
  return (
    <Card>
      <CardContent>
        <ErrorState title={title} description={description} error={error} onRetry={onRetry}>
          {backToLobby}
        </ErrorState>
      </CardContent>
    </Card>
  );
}

/** Fechamento da partida: o vencedor e o pódio, os destaques e o relatório da partida inteira. */
function MatchResult({ simulation }: { simulation: SimulationListItem }) {
  const simulationId = simulation.id;
  const { user } = useAuth();
  const { data: cached, error, refetch, isFetchedAfterMount } = useStatisticsReport("overview", [simulationId]);
  // O relatório em cache pode ser o da partida em andamento (mesma chave das Estatísticas): o veredito sai só da busca feita ao abrir o resultado
  const overview = isFetchedAfterMount && !error ? cached : undefined;

  if (error && !overview) {
    return (
      <ResultErrorCard
        title="Não conseguimos carregar o resultado"
        description="A partida terminou e está salva. Tente de novo ou volte ao lobby: o resultado fica em “Simulações salvas”."
        error={error}
        onRetry={() => void refetch()}
      />
    );
  }

  if (overview && overview.players.length === 0) {
    return (
      <Card>
        <CardContent>
          <Empty>
            <EmptyHeader>
              <EmptyMedia variant="icon">
                <Flag />
              </EmptyMedia>
              <EmptyTitle>Essa partida terminou sem resultado</EmptyTitle>
              <EmptyDescription>
                Ninguém chegou a ter patrimônio registrado: ela foi encerrada antes do primeiro pregão.
              </EmptyDescription>
            </EmptyHeader>
            <EmptyContent>
              <Button nativeButton={false} render={<Link to="/lobby" />}>
                Voltar ao lobby
              </Button>
            </EmptyContent>
          </Empty>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="grid gap-5">
      {overview ? (
        <>
          <MatchHero report={overview} simulation={simulation} currentPlayerName={user?.nickname} />
          {overview.teams.length > 0 && <TeamPullers report={overview} currentPlayerName={user?.nickname} />}
          <HighlightsRow
            simulationId={simulationId}
            currentPlayerName={user?.nickname}
            currentPlayerColor={overview.players.find((p) => p.player_nickname === user?.nickname)?.color}
            teamOf={
              overview.teams.length > 0
                ? (nickname) => overview.players.find((p) => p.player_nickname === nickname)?.team
                : undefined
            }
            teamNaming={overview.team_naming}
            teamNameOf={teamNameLookup(overview.teams)}
          />
          <MatchAchievements simulationId={simulationId} />
        </>
      ) : (
        <>
          <MatchHeroSkeleton />
          <HighlightsSkeleton />
        </>
      )}

      {/* Relatório da partida: as mesmas abas das Estatísticas, congeladas no último dia */}
      <StatisticsReport
        title="Relatório da partida"
        simulationIds={[simulationId]}
        currentPlayerName={user?.nickname}
      />
    </div>
  );
}
