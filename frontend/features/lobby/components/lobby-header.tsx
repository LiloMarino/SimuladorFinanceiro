import { useState } from "react";
import { toast } from "sonner";
import { Link } from "react-router-dom";
import { Copy, Medal, TriangleAlert } from "lucide-react";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { useCan } from "@/shared/hooks/useCan";
import { Button } from "@/shared/components/ui/button";
import { BrandMark } from "@/shared/components/brand-mark";
import { docsUrl } from "@/shared/lib/docs-url";
import { useAchievementTally } from "@/shared/hooks/queries/useAchievementTally";
import { useTunnelStatus } from "../hooks/queries/useTunnelStatus";
import { useStartTunnel } from "../hooks/mutations/useStartTunnel";
import { LobbyTutorialButton } from "@/features/lobby/components/lobby-button";
import type { SimulationSettings } from "@/types";
import { PreparationButton } from "./preparation/preparation-button";

const FIREWALL_DOCS_URL = docsUrl("como-usar/multiplayer#amigos-não-conseguem-entrar");

type LobbyHeaderProps = {
  isHost: boolean;
  hostNickname: string;
  rules: SimulationSettings["simulation"];
  selectedSimulationId: SimulationSettings["selected_simulation_id"];
  professions: boolean;
  savedPlayers: SimulationSettings["selected_players"];
};

/** Topo do lobby: de quem é a sala e o link para chamar os outros. */
export function LobbyHeader({
  isHost,
  hostNickname,
  rules,
  selectedSimulationId,
  professions,
  savedPlayers,
}: LobbyHeaderProps) {
  const { data: tunnelStatus } = useTunnelStatus();
  const { mutate: startTunnel, isPending: tunnelLoading } = useStartTunnel();
  const [copyFailed, setCopyFailed] = useState(false);
  const tally = useAchievementTally();
  const canOpenTunnel = useCan("OPEN_TUNNEL");

  // O provider "lan" também responde como ativo, mas o link dele só vale na rede local
  const publicLink = tunnelStatus?.active && tunnelStatus.provider !== "lan" ? tunnelStatus.url : null;
  const shareableLink = tunnelStatus?.url ?? `http://${window.location.host}`;

  // O navegador só libera a área de transferência em https (ou localhost)
  const copyLink = async () => {
    try {
      await navigator.clipboard.writeText(shareableLink);
      setCopyFailed(false);
      toast.success("Link copiado");
    } catch {
      setCopyFailed(true);
    }
  };

  return (
    <header className="grid gap-3.5">
      {/* Título e atalhos */}
      <div className="flex items-center justify-between gap-4">
        <div className="flex min-w-0 items-center gap-3">
          <BrandMark variant="square" />
          <div className="grid min-w-0">
            <h1 className="truncate text-xl font-bold">Sala {hostNickname ? `de ${hostNickname}` : ""}</h1>
            <span className="truncate text-muted-foreground">
              {isHost ? "Aguardando você iniciar · você é o host" : `Aguardando ${hostNickname} iniciar`}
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

      {/* Convite */}
      <div className="grid gap-2 rounded-xl border bg-card py-2.5 pr-3 pl-4">
        <div className="flex items-center gap-4">
          <span className="shrink-0 text-xs font-medium text-muted-foreground">
            Convide pelo link · {publicLink ? "internet" : "rede local"}
          </span>
          <output className="flex h-10 min-w-0 flex-1 items-center truncate rounded-lg border border-input bg-subtle px-3 font-mono text-[13px] select-all">
            {shareableLink}
          </output>
          <Button variant="dark" onClick={() => void copyLink()}>
            <Copy />
            Copiar
          </Button>
          {/* Ajuda para quem não consegue entrar */}
          {isHost && (
            <a
              href={FIREWALL_DOCS_URL}
              target="_blank"
              rel="noreferrer"
              className="shrink-0 text-[13px] text-muted-foreground hover:underline"
            >
              Amigos não conseguem entrar?
            </a>
          )}
        </div>
        {copyFailed && (
          <Alert variant="warning">
            <TriangleAlert />
            <AlertDescription>
              O navegador só copia sozinho em https. Selecione o link e copie com Ctrl+C.
            </AlertDescription>
          </Alert>
        )}
        {canOpenTunnel && tunnelStatus && !tunnelStatus.active && (
          <Button
            variant="link"
            size="sm"
            className="self-start"
            disabled={tunnelLoading}
            onClick={() => startTunnel()}
          >
            {tunnelLoading ? "Gerando link público…" : "Gerar link público pra quem está fora da rede →"}
          </Button>
        )}
      </div>
    </header>
  );
}
