import { useState } from "react";
import { toast } from "sonner";
import { Copy, TriangleAlert } from "lucide-react";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { Progress } from "@/shared/components/ui/progress";
import { Spinner } from "@/shared/components/ui/spinner";
import { docsUrl } from "@/shared/lib/docs-url";
import { useCan } from "@/shared/hooks/useCan";
import { useTunnelStatus } from "@/shared/hooks/queries/useTunnelStatus";
import { useStartTunnel } from "@/shared/hooks/mutations/useStartTunnel";
import { useStopTunnel } from "@/shared/hooks/mutations/useStopTunnel";
import type { TunnelStatus } from "@/types";

const FIREWALL_DOCS_URL = docsUrl("como-usar/multiplayer#amigos-não-conseguem-entrar");

const LINK_WARNING = "O link muda a cada vez que é gerado, e quem tiver o link entra na sala.";

/** Quadro com os dois convites da sala: o da rede local e o da internet. */
export function InviteBanner() {
  const canOpenTunnel = useCan("OPEN_TUNNEL");
  const { data: status } = useTunnelStatus();
  const [copyFailed, setCopyFailed] = useState(false);

  // O navegador só libera a área de transferência em https (ou localhost)
  const copyLink = async (link: string) => {
    try {
      await navigator.clipboard.writeText(link);
      setCopyFailed(false);
      toast.success("Link copiado");
    } catch {
      setCopyFailed(true);
    }
  };

  // Desligado, o link da internet é só um botão do host
  const showInternet = status && (canOpenTunnel || status.internet_state !== "off");

  return (
    <div className="grid gap-2 rounded-xl border bg-card py-2.5 pr-3 pl-4">
      <div className="grid grid-cols-[max-content_minmax(0,1fr)] items-center gap-x-4 gap-y-2">
        {/* Rede local */}
        <span className="text-xs font-medium text-muted-foreground">Convide pelo link · rede local</span>
        <div className="flex items-center gap-4">
          <LinkField
            link={status?.lan_url ?? `http://${window.location.host}`}
            copyLabel="Copiar o link da rede local"
            onCopy={copyLink}
          />
          {/* Ajuda para quem não consegue entrar */}
          {canOpenTunnel && (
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
        {/* Internet */}
        {showInternet && (
          <>
            <span className="text-xs font-medium text-muted-foreground">Convide pelo link · internet</span>
            <InternetLink status={status} canOpenTunnel={canOpenTunnel} onCopy={copyLink} />
          </>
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
    </div>
  );
}

type LinkFieldProps = {
  link: string;
  copyLabel: string;
  onCopy: (link: string) => Promise<void>;
};

function LinkField({ link, copyLabel, onCopy }: LinkFieldProps) {
  return (
    <>
      <output className="flex h-10 min-w-0 flex-1 items-center truncate rounded-lg border border-input bg-subtle px-3 font-mono text-[13px] select-all">
        {link}
      </output>
      <Button variant="dark" aria-label={copyLabel} onClick={() => void onCopy(link)}>
        <Copy />
        Copiar
      </Button>
    </>
  );
}

type InternetLinkProps = {
  status: TunnelStatus;
  canOpenTunnel: boolean;
  onCopy: LinkFieldProps["onCopy"];
};

function InternetLink({ status, canOpenTunnel, onCopy }: InternetLinkProps) {
  const start = useStartTunnel();
  const stop = useStopTunnel();

  const cancelButton = canOpenTunnel && (
    <Button variant="ghost" size="sm" disabled={stop.isPending} onClick={() => stop.mutate()}>
      Cancelar
    </Button>
  );

  switch (status.internet_state) {
    case "off":
      return (
        <div className="flex items-center gap-3">
          <Button variant="outline" disabled={start.isPending} onClick={() => start.mutate()}>
            Gerar link pela internet
          </Button>
          <span className="text-[13px] text-muted-foreground">Para quem está fora da sua rede. {LINK_WARNING}</span>
        </div>
      );
    case "downloading":
      return (
        <div className="flex min-h-10 items-center gap-3 text-[13px]">
          <span className="shrink-0">
            Baixando o que o link precisa, só na primeira vez
            {status.download_percent !== null && <span className="tabular-nums"> · {status.download_percent}%</span>}
          </span>
          {status.download_percent === null ? (
            <Spinner />
          ) : (
            <Progress
              value={status.download_percent}
              size="md"
              className="min-w-0 flex-1"
              aria-label="Download do que o link precisa"
            />
          )}
          {cancelButton}
        </div>
      );
    case "connecting":
      return (
        <div className="flex min-h-10 items-center gap-3 text-[13px]">
          <Spinner />
          <span>Gerando o link…</span>
          {cancelButton}
        </div>
      );
    case "online":
      return (
        <div className="grid gap-1">
          <div className="flex items-center gap-4">
            <LinkField link={status.internet_url ?? ""} copyLabel="Copiar o link da internet" onCopy={onCopy} />
            {canOpenTunnel && (
              <Button variant="outline" disabled={stop.isPending} onClick={() => stop.mutate()}>
                Desligar
              </Button>
            )}
          </div>
          <span className="text-xs text-muted-foreground">{LINK_WARNING}</span>
        </div>
      );
    case "failed":
      return (
        <div className="flex items-center gap-3">
          <Alert variant="warning" size="sm" className="min-w-0 flex-1">
            <TriangleAlert />
            <AlertDescription>{status.error}</AlertDescription>
          </Alert>
          {canOpenTunnel && (
            <Button variant="outline" disabled={start.isPending} onClick={() => start.mutate()}>
              Tentar de novo
            </Button>
          )}
        </div>
      );
  }
}
