import { Copy, Globe, TriangleAlert } from "lucide-react";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Progress } from "@/shared/components/ui/progress";
import { Spinner } from "@/shared/components/ui/spinner";
import { useInvite } from "@/shared/hooks/useInvite";
import { COPY_FAILED, FIREWALL_DOCS_URL, LINK_WARNING } from "@/shared/lib/invite";

type Invite = ReturnType<typeof useInvite>;

/** Os links da sala durante a partida, para o host. */
export function InviteCard() {
  const invite = useInvite();
  const { status } = invite;

  if (!status) return null;

  // No ar, o link da internet serve a todos e vem primeiro
  const isOnline = status.internet_state === "online";
  const internet = <InternetLink status={status} invite={invite} />;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Convite da sala</CardTitle>
        <CardDescription>Os links para chamar gente para esta partida.</CardDescription>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-1 gap-4">
          {isOnline && internet}
          {/* Rede local */}
          <div className="grid grid-cols-1 gap-1.5">
            <div className="flex items-center justify-between gap-3">
              <span className="font-semibold">Rede local</span>
              <a
                href={FIREWALL_DOCS_URL}
                target="_blank"
                rel="noreferrer"
                className="text-xs text-muted-foreground underline underline-offset-3 hover:text-foreground"
              >
                Amigos não conseguem entrar?
              </a>
            </div>
            <LinkRow name="Rede local" link={invite.lanUrl} invite={invite} />
          </div>
          {!isOnline && internet}
          {invite.copyFailed && (
            <Alert variant="warning">
              <TriangleAlert />
              <AlertDescription>{COPY_FAILED}</AlertDescription>
            </Alert>
          )}
        </div>
      </CardContent>
    </Card>
  );
}

function LinkRow({ name, link, invite }: { name: string; link: string; invite: Invite }) {
  return (
    <div className="flex items-center justify-between gap-3 rounded-lg bg-subtle px-3 py-2">
      <output className="min-w-0 truncate font-mono text-[13px] select-all" title={link}>
        {invite.display(link)}
      </output>
      <Button variant="ghost" size="xs" aria-label={`Copiar o link: ${name}`} onClick={() => invite.copy(link)}>
        <Copy />
        Copiar
      </Button>
    </div>
  );
}

type InternetLinkProps = { status: NonNullable<Invite["status"]>; invite: Invite };

function InternetLink({ status, invite }: InternetLinkProps) {
  const cancelButton = (
    <Button variant="ghost" size="xs" disabled={invite.isTurningOff} onClick={invite.turnOff}>
      Cancelar
    </Button>
  );

  switch (status.internet_state) {
    case "off":
      return (
        <div className="grid grid-cols-1 gap-1.5">
          <div className="flex items-center justify-between gap-3">
            <div className="grid">
              <span className="font-semibold">Internet</span>
              <span className="text-xs text-muted-foreground">Para quem está fora da sua rede.</span>
            </div>
            <Button variant="outline" size="sm" disabled={invite.isGenerating} onClick={invite.generate}>
              <Globe />
              Gerar link
            </Button>
          </div>
          <span className="text-xs text-muted-foreground">{LINK_WARNING}</span>
        </div>
      );
    case "downloading":
      return (
        <div className="grid grid-cols-1 gap-1.5">
          <div className="flex items-center justify-between gap-3">
            <span className="font-semibold">Internet</span>
            {cancelButton}
          </div>
          <span className="text-[13px] text-muted-foreground">
            Baixando o que o link precisa, só na primeira vez
            {status.download_percent !== null && <span className="tabular-nums"> · {status.download_percent}%</span>}
          </span>
          {status.download_percent === null ? (
            <Spinner />
          ) : (
            <Progress value={status.download_percent} size="md" aria-label="Download do que o link precisa" />
          )}
        </div>
      );
    case "connecting":
      return (
        <div className="grid grid-cols-1 gap-1.5">
          <div className="flex items-center justify-between gap-3">
            <span className="font-semibold">Internet</span>
            {cancelButton}
          </div>
          <span className="flex items-center gap-2 text-[13px] text-muted-foreground">
            <Spinner />
            Gerando o link…
          </span>
        </div>
      );
    case "online":
      return (
        <div className="grid grid-cols-1 gap-1.5">
          <div className="flex items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <span className="font-semibold">Internet</span>
              <Badge variant="success">No ar</Badge>
            </div>
            <Button variant="ghost" size="xs" disabled={invite.isTurningOff} onClick={invite.turnOff}>
              Desligar
            </Button>
          </div>
          <LinkRow name="Internet" link={status.internet_url ?? ""} invite={invite} />
          <span className="text-xs text-muted-foreground">{LINK_WARNING}</span>
        </div>
      );
    case "failed":
      return (
        <div className="grid grid-cols-1 gap-1.5">
          <div className="flex items-center justify-between gap-3">
            <span className="font-semibold">Internet</span>
            <Button variant="outline" size="sm" disabled={invite.isGenerating} onClick={invite.generate}>
              Gerar outro
            </Button>
          </div>
          <Alert variant="warning" size="sm">
            <TriangleAlert />
            <AlertDescription>{status.error}</AlertDescription>
          </Alert>
        </div>
      );
  }
}
