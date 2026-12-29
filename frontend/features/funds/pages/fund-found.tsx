import { Navigate } from "react-router-dom";
import { CardState } from "@/shared/components/card-state";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { useMyFund } from "@/shared/hooks/queries/useMyFund";
import { usePortfolio } from "@/shared/hooks/queries/usePortfolio";
import { usePlayerId } from "@/shared/hooks/usePlayerId";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { useSimulation } from "@/shared/hooks/useSimulation";
import { FundFoundForm } from "../components/fund-found-form";
import { useFunds } from "../hooks/queries/useFunds";
import { isHeldBy } from "../lib/fund-room";

/** Fundar a gestora: resolve a carteira e os tetos de taxa da partida e entrega o formulário já com eles. */
export default function FundFoundPage() {
  usePageLabel("Fundar gestora");
  const playerId = usePlayerId();
  const { data: funds } = useFunds();
  const { simulation } = useSimulation();
  const { data: portfolio, error, refetch } = usePortfolio();
  const rules = simulation?.simulation;
  const profile = useMyFund();

  // Quem tem gestora (gerida, congelada ou em licença) volta a Fundar negócio, que leva à dele
  if (playerId !== null && funds?.some((fund) => isHeldBy(fund, playerId))) {
    return <Navigate to="/ventures/new" replace />;
  }

  if (!portfolio || !rules || profile.isPending) {
    return (
      <CardState
        bare
        label="Carregando a carteira"
        error={error}
        onRetry={() => void refetch()}
        errorTitle="Não deu para carregar a sua carteira"
      >
        <Skeleton className="h-16" />
        <Skeleton className="h-80" />
      </CardState>
    );
  }

  return (
    <>
      <header className="grid gap-1">
        <h1 className="text-2xl font-bold">Fundar uma gestora</h1>
        <p className="text-[13px] text-muted-foreground">
          Quatro passos: o nome, o que você leva da carteira, as taxas que vai cobrar e o tipo de risco.
        </p>
      </header>
      <FundFoundForm
        portfolio={portfolio}
        maxManagement={rules.fund_max_management_fee}
        maxPerformance={rules.fund_max_performance_fee}
        startingCash={rules.starting_cash}
        saved={profile.data ?? null}
      />
    </>
  );
}
