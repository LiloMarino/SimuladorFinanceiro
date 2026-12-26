import { CircleHelp, Copy, Globe, TriangleAlert } from "lucide-react";
import { InfoHint } from "@/shared/components/info-hint";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { Progress } from "@/shared/components/ui/progress";
import { Spinner } from "@/shared/components/ui/spinner";
import { useInvite } from "@/shared/hooks/useInvite";
import { COPY_FAILED, FIREWALL_DOCS_URL, LINK_WARNING } from "@/shared/lib/invite";

type Invite = ReturnType<typeof useInvite>;

/** Faixa do lobby com os links da sala: o da rede local e o da internet. */
export function InviteStrip() {
  const invite = useInvite();
  const { status, canOpenTunnel } = invite;

  // Desligado, o link da internet é só um botão do host
  const showInternet = status && (canOpenTunnel || status.internet_state !== "off");

  return (
    <div className="grid gap-2 rounded-xl border bg-card py-2.5 pr-3 pl-4">
      <div className="flex min-h-8 items-center gap-3 text-[13px]">
        <span className="shrink-0 text-sm font-semibold">Convide</span>
        <div className="shrink-0">
          <LinkChip name="Rede local" link={invite.lanUrl} invite={invite} />
        </div>
        {showInternet && <InternetLink status={status} invite={invite} />}
        {/* Ajuda */}
        {canOpenTunnel && (
          <div className="ml-auto flex shrink-0">
            <InfoHint icon={CircleHelp} label="Ajuda sobre o convite" interactive>
              <p>{LINK_WARNING}</p>
              <a
                href={FIREWALL_DOCS_URL}
                target="_blank"
                rel="noreferrer"
                className="mt-1.5 inline-block font-semibold text-primary hover:underline"
              >
                Amigos não conseguem entrar?
              </a>
            </InfoHint>
          </div>
        )}
      </div>
      {invite.copyFailed && (
        <Alert variant="warning">
          <TriangleAlert />
          <AlertDescription>{COPY_FAILED}</AlertDescription>
        </Alert>
      )}
    </div>
  );
}

function LinkChip({ name, link, invite }: { name: string; link: string; invite: Invite }) {
  return (
    <div className="flex h-8 min-w-0 items-center gap-2 rounded-lg border bg-subtle pr-1 pl-2.5">
      <span className="shrink-0 text-xs font-medium text-muted-foreground">{name}</span>
      <output className="truncate font-mono select-all" title={link}>
        {invite.display(link)}
      </output>
      <Button
        variant="ghost"
        size="icon-xs"
        aria-label={`Copiar o link: ${name}`}
        title="Copiar"
        onClick={() => invite.copy(link)}
      >
        <Copy />
      </Button>
    </div>
  );
}

type InternetLinkProps = { status: NonNullable<Invite["status"]>; invite: Invite };

function InternetLink({ status, invite }: InternetLinkProps) {
  const { canOpenTunnel } = invite;

  const cancelButton = canOpenTunnel && (
    <Button variant="ghost" size="sm" disabled={invite.isTurningOff} onClick={invite.turnOff}>
      Cancelar
    </Button>
  );

  switch (status.internet_state) {
    case "off":
      return (
        <>
          <Button variant="outline" size="sm" disabled={invite.isGenerating} onClick={invite.generate}>
            <Globe />
            Gerar link pela internet
          </Button>
          <span className="truncate text-muted-foreground">Para quem está fora da sua rede</span>
        </>
      );
    case "downloading":
      return (
        <>
          <span className="shrink-0">
            Baixando, só na primeira vez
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
        </>
      );
    case "connecting":
      return (
        <>
          <Spinner />
          <span>Gerando o link…</span>
          {cancelButton}
        </>
      );
    case "online":
      return (
        <>
          <LinkChip name="Internet" link={status.internet_url ?? ""} invite={invite} />
          {canOpenTunnel && (
            <Button variant="ghost" size="sm" disabled={invite.isTurningOff} onClick={invite.turnOff}>
              Desligar
            </Button>
          )}
        </>
      );
    case "failed":
      return (
        <>
          <div className="min-w-0">
            <Alert variant="warning" size="sm">
              <TriangleAlert />
              <AlertDescription>{status.error}</AlertDescription>
            </Alert>
          </div>
          {canOpenTunnel && (
            <Button variant="outline" size="sm" disabled={invite.isGenerating} onClick={invite.generate}>
              Gerar outro
            </Button>
          )}
        </>
      );
  }
}
