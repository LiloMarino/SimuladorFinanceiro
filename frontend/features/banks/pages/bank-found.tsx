import { Navigate } from "react-router-dom";
import { CardState } from "@/shared/components/card-state";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { useBanks } from "@/shared/hooks/queries/useBanks";
import { useMyBank } from "@/shared/hooks/queries/useMyBank";
import { usePortfolio } from "@/shared/hooks/queries/usePortfolio";
import { usePlayerId } from "@/shared/hooks/usePlayerId";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { useSimulation } from "@/shared/hooks/useSimulation";
import { BankFoundForm } from "../components/bank-found-form";

/** Fundar o banco: resolve a sala e a carteira e entrega o formulário já com elas. */
export default function BankFoundPage() {
  usePageLabel("Fundar banco");
  const playerId = usePlayerId();
  const { data: room, error: roomError, refetch: refetchRoom } = useBanks();
  const { data: portfolio, error, refetch } = usePortfolio();
  const rules = useSimulation().simulation?.simulation;
  const profile = useMyBank();

  if (!room || !portfolio || !rules || profile.isPending || playerId === null) {
    return (
      <CardState
        bare
        label="Carregando a carteira"
        error={roomError ?? error}
        onRetry={() => void Promise.all([refetchRoom(), refetch()])}
        errorTitle="Não deu para carregar a fundação do banco"
      >
        <Skeleton className="h-16" />
        <Skeleton className="h-80" />
      </CardState>
    );
  }

  // Cada jogador tem um banco, e quem perdeu o seu espera: os dois casos ficam com a lista
  const own = room.banks.find((bank) => bank.owner_player_id === playerId);
  if (own) return <Navigate to={`/banks/${own.id}`} replace />;
  if (room.blocked_until !== null) return <Navigate to="/banks" replace />;

  return (
    <>
      <header className="grid gap-1">
        <h1 className="text-2xl font-bold">Fundar um banco</h1>
        <p className="text-[13px] text-muted-foreground">
          O banco capta vendendo CDB, LCI e LCA, empresta ao público e vive da diferença entre os juros.
        </p>
      </header>
      <BankFoundForm
        cash={portfolio.cash}
        minimumCapital={room.minimum_capital}
        startingCash={rules.starting_cash}
        saved={profile.data ?? null}
      />
    </>
  );
}
