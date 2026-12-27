import { CardState } from "@/shared/components/card-state";
import { Skeleton } from "@/shared/components/ui/skeleton";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { CompanyRanking } from "../components/company-ranking";
import { CompanyRoomList } from "../components/company-room-list";
import { useCompanies } from "../hooks/queries/useCompanies";
import { useCompanyRanking } from "../hooks/queries/useCompanyRanking";

/** O ranking dos setores, com o próprio carregamento: a lista não espera por ele. */
function RankingSection() {
  const { data: ranking, error, refetch } = useCompanyRanking();

  if (!ranking) {
    return (
      <CardState
        title="Ranking dos setores"
        label="Carregando o ranking dos setores"
        error={error}
        onRetry={() => void refetch()}
        errorTitle="Não deu para carregar o ranking"
      >
        <Skeleton className="h-48" />
      </CardState>
    );
  }

  return <CompanyRanking ranking={ranking} />;
}

/** As empresas da sala, a de quem vê primeiro, e o ranking de cada setor. */
export default function CompaniesPage() {
  usePageLabel("Empresas");
  const { data: room, error, refetch } = useCompanies();

  if (!room) {
    return (
      <CardState
        bare
        label="Carregando as empresas"
        error={error}
        onRetry={() => void refetch()}
        errorTitle="Não deu para carregar as empresas"
      >
        <Skeleton className="h-32" />
        <Skeleton className="h-72" />
      </CardState>
    );
  }

  return (
    <>
      <CompanyRoomList room={room} />
      <RankingSection />
    </>
  );
}
