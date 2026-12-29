import { Navigate } from "react-router-dom";
import { CardState } from "@/shared/components/card-state";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { useMyCompany } from "@/shared/hooks/queries/useMyCompany";
import { usePortfolio } from "@/shared/hooks/queries/usePortfolio";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { useSimulation } from "@/shared/hooks/useSimulation";
import { CompanyFoundForm } from "../components/company-found-form";
import { useCompanies } from "../hooks/queries/useCompanies";

/** Fundar a empresa: resolve a sala e a carteira e entrega o formulário já com elas. */
export default function CompanyFoundPage() {
  usePageLabel("Fundar empresa");
  const { data: room, error: roomError, refetch: refetchRoom } = useCompanies();
  const { data: portfolio, error, refetch } = usePortfolio();
  const rules = useSimulation().simulation?.simulation;
  const profile = useMyCompany();

  if (!room || !portfolio || !rules || profile.isPending) {
    return (
      <CardState
        bare
        label="Carregando a carteira"
        error={roomError ?? error}
        onRetry={() => void Promise.all([refetchRoom(), refetch()])}
        errorTitle="Não deu para carregar a fundação da empresa"
      >
        <Skeleton className="h-16" />
        <Skeleton className="h-80" />
      </CardState>
    );
  }

  // Cada jogador tem uma empresa, e quem perdeu a sua espera: os dois casos ficam com a lista
  const own = room.companies.find((company) => company.is_mine && company.broken_on === null);
  if (own) return <Navigate to={`/companies/${own.company_id}`} replace />;
  if (room.blocked_until !== null) return <Navigate to="/companies" replace />;

  return (
    <>
      <header className="grid gap-1">
        <h1 className="text-2xl font-bold">Fundar uma empresa</h1>
        <p className="text-[13px] text-muted-foreground">
          A empresa compra material, produz e vende num setor. Escolha o setor pelo que mexe com a venda dele.
        </p>
      </header>
      <CompanyFoundForm
        cash={portfolio.cash}
        room={room}
        startingCash={rules.starting_cash}
        saved={profile.data ?? null}
      />
    </>
  );
}
