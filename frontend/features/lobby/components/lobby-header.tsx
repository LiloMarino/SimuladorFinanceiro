import { Link } from "react-router-dom";
import { Medal } from "lucide-react";
import { useCan } from "@/shared/hooks/useCan";
import { Button } from "@/shared/components/ui/button";
import { BrandMark } from "@/shared/components/brand-mark";
import { useAchievementTally } from "@/shared/hooks/queries/useAchievementTally";
import { LobbyTutorialButton } from "@/features/lobby/components/lobby-button";
import { InviteBanner } from "@/shared/components/invite-banner";
import type { SimulationSettings } from "@/types";
import { PreparationButton } from "./preparation/preparation-button";

type LobbyHeaderProps = {
  isHost: boolean;
  hostNickname: string;
  rules: SimulationSettings["simulation"];
  selectedSimulationId: SimulationSettings["selected_simulation_id"];
  professions: boolean;
  savedPlayers: SimulationSettings["selected_players"];
};

/** Topo do lobby: de quem é a sala e os links para chamar os outros. */
export function LobbyHeader({
  isHost,
  hostNickname,
  rules,
  selectedSimulationId,
  professions,
  savedPlayers,
}: LobbyHeaderProps) {
  const tally = useAchievementTally();
  const canRunMatch = useCan("RUN_MATCH");
  const waitingFor = canRunMatch ? `você ou ${hostNickname}` : hostNickname;

  return (
    <header className="grid gap-3.5">
      {/* Título e atalhos */}
      <div className="flex items-center justify-between gap-4">
        <div className="flex min-w-0 items-center gap-3">
          <BrandMark variant="square" />
          <div className="grid min-w-0">
            <h1 className="truncate text-xl font-bold">Sala {hostNickname ? `de ${hostNickname}` : ""}</h1>
            <span className="truncate text-muted-foreground">
              {isHost ? "Aguardando você iniciar · você é o host" : `Aguardando ${waitingFor} iniciar`}
            </span>
          </div>
        </div>
        <div className="flex shrink-0 items-center gap-2">
          <PreparationButton
            rules={rules}
            selectedSimulationId={selectedSimulationId}
            professions={professions}
            savedPlayers={savedPlayers}
          />
          <Button variant="outline" nativeButton={false} render={<Link to="/achievements" />}>
            <Medal />
            Conquistas
            {tally && (
              <span className="text-muted-foreground tabular-nums">
                {tally.unlocked}/{tally.total}
              </span>
            )}
            {tally?.hasNew && <span aria-label="Conquista nova" className="size-1.5 rounded-full bg-toast-warning" />}
          </Button>
          <LobbyTutorialButton />
        </div>
      </div>

      <InviteBanner />
    </header>
  );
}
