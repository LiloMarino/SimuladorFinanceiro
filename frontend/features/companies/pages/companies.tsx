import { CardState } from "@/shared/components/card-state";
import { Skeleton } from "@/shared/components/ui/skeleton";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { CompanyRoomList } from "../components/company-room-list";
import { useCompanies } from "../hooks/queries/useCompanies";

/** As empresas da sala, a de quem vê primeiro. */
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

  return <CompanyRoomList room={room} />;
}
