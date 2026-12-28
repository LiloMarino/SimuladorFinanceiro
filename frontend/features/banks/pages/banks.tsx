import { useLocation } from "react-router-dom";
import { CardState } from "@/shared/components/card-state";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { useBanks } from "@/shared/hooks/queries/useBanks";
import { usePlayerId } from "@/shared/hooks/usePlayerId";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { BankRanking } from "../components/bank-ranking";
import { BankRoomList } from "../components/bank-room-list";

/** Os bancos da sala, o de quem vê primeiro. */
export default function BanksPage() {
  usePageLabel("Bancos");
  const playerId = usePlayerId();
  const { data: room, error, refetch } = useBanks();
  // O painel manda de volta para cá com o nome do banco que saiu da sala
  const gone = (useLocation().state as { gone?: string } | null)?.gone;

  if (!room || playerId === null) {
    return (
      <CardState
        bare
        label="Carregando os bancos"
        error={error}
        onRetry={() => void refetch()}
        errorTitle="Não deu para carregar os bancos"
      >
        <Skeleton className="h-32" />
        <Skeleton className="h-72" />
      </CardState>
    );
  }

  return (
    <>
      <BankRoomList room={room} playerId={playerId} gone={gone} />
      <BankRanking ranking={room.ranking} banks={room.banks} playerId={playerId} />
    </>
  );
}
