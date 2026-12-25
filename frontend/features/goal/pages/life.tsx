import { Navigate } from "react-router-dom";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { ErrorState } from "@/shared/components/error-state";
import { Card, CardContent } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { useLifeStatus } from "@/shared/hooks/queries/useLifeStatus";
import { useSimulationState } from "@/shared/hooks/queries/useSimulationState";
import { useSimulation } from "@/shared/hooks/useSimulation";
import { hasIndependenceGoal } from "@/shared/lib/game-types";
import { LifeCard } from "../components/life-card";
import { LifeHistory } from "../components/life-history";

/** A vida financeira fora do viver de renda, que a mostra junto da Meta. */
export default function LifePage() {
  usePageLabel("Vida financeira");
  const { simulation } = useSimulation();
  const { data: life, error, refetch } = useLifeStatus();
  const { data: state } = useSimulationState();
  const match = simulation?.simulation;

  if (!match?.life_enabled) return <Navigate to="/portfolio" replace />;
  if (hasIndependenceGoal(match.game_type)) return <Navigate to="/goal" replace />;

  if (!life || state?.cash === undefined) {
    return error ? (
      <Card>
        <CardContent>
          <ErrorState
            title="Não deu pra carregar a vida financeira"
            description="A partida continua rodando. Tente de novo; se persistir, o servidor do host pode ter caído."
            error={error}
            onRetry={() => void refetch()}
          />
        </CardContent>
      </Card>
    ) : (
      <div className="grid gap-5">
        <Skeleton className="h-72" />
        <Skeleton className="h-64" />
      </div>
    );
  }

  return (
    <>
      <LifeCard life={life} match={match} cash={state.cash} projection={null} />
      <LifeHistory life={life} />
    </>
  );
}
