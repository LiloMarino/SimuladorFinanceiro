import { Clock, History, Lock, Play, RefreshCw, Zap } from "lucide-react";
import { Button } from "@/shared/components/ui/button";
import { Spinner } from "@/shared/components/ui/spinner";
import { ChallengeStartWarning } from "@/features/lobby/candle-challenge/components/challenge-start-warning";
import { PendingInvitesStart } from "../preparation/room-preparation";

/** Os motivos do botão travado, escritos embaixo dele. */
function BlockerList({ blockers }: { blockers: string[] }) {
  if (blockers.length === 0) return null;
  return (
    <ul className="grid gap-1 text-sm text-muted-foreground">
      {blockers.map((reason) => (
        <li key={reason} className="flex items-start justify-center gap-2">
          <Lock className="mt-0.5 size-4 shrink-0" />
          {reason}
        </li>
      ))}
    </ul>
  );
}

type ContinueActionsProps = {
  simulationName: string;
  /** A pergunta do desafio da vela em andamento; nula quando não há desafio */
  challengeQuestion: number | null;
  continuing: boolean;
  busy: boolean;
  /** Os motivos que travam o botão; vazio quando ele está liberado */
  blockers: string[];
  onContinue: () => void;
  onOpenSaved: () => void;
};

/** Partida salva selecionada, para quem toca a partida: continuar ou trocar de partida. */
export function ContinueActions({
  simulationName,
  challengeQuestion,
  continuing,
  busy,
  blockers,
  onContinue,
  onOpenSaved,
}: ContinueActionsProps) {
  const disabled = busy || blockers.length > 0;
  return (
    <div className="grid gap-2">
      {challengeQuestion !== null ? (
        <ChallengeStartWarning
          question={challengeQuestion}
          pending={continuing}
          disabled={disabled}
          onConfirm={onContinue}
        />
      ) : (
        <Button size="xl" className="min-w-0" disabled={disabled} onClick={onContinue}>
          {continuing ? <Spinner /> : <Play />}
          <span className="min-w-0 truncate">Continuar {simulationName}</span>
        </Button>
      )}
      <BlockerList blockers={blockers} />
      <Button variant="outline" disabled={busy} onClick={onOpenSaved}>
        <RefreshCw />
        Trocar partida
      </Button>
    </div>
  );
}

type NewGameActionsProps = {
  /** A pergunta do desafio da vela em andamento; nula quando não há desafio */
  challengeQuestion: number | null;
  creating: boolean;
  busy: boolean;
  /** Os motivos que travam o botão; vazio quando ele está liberado */
  blockers: string[];
  /** Convites de partido sem resposta; zero quando a expansão do governo está desligada */
  pendingInvites: number;
  hasSavedSimulations: boolean;
  onCreate: () => void;
  onOpenSaved: () => void;
};

/** Partida nova, para quem toca a partida: iniciar, com o aviso que pede confirmação, ou escolher uma salva. */
export function NewGameActions({
  challengeQuestion,
  creating,
  busy,
  blockers,
  pendingInvites,
  hasSavedSimulations,
  onCreate,
  onOpenSaved,
}: NewGameActionsProps) {
  const disabled = busy || blockers.length > 0;
  return (
    <>
      {challengeQuestion !== null ? (
        <ChallengeStartWarning
          question={challengeQuestion}
          pending={creating}
          disabled={disabled}
          onConfirm={onCreate}
        />
      ) : pendingInvites > 0 ? (
        <PendingInvitesStart count={pendingInvites} pending={creating} disabled={disabled} onConfirm={onCreate} />
      ) : (
        <Button size="xl" disabled={disabled} onClick={onCreate}>
          {creating ? <Spinner /> : <Zap />}
          Iniciar nova simulação
        </Button>
      )}
      <BlockerList blockers={blockers} />
      {/* Sem partida salva não há o que escolher */}
      {hasSavedSimulations && (
        <Button variant="outline" disabled={busy} onClick={onOpenSaved}>
          <History />
          Escolher partida salva
        </Button>
      )}
    </>
  );
}

type WaitingForHostProps = {
  hostNickname: string;
  /** Nome da partida salva selecionada; ausente quando a partida é nova */
  simulationName: string | undefined;
};

/** Quem não toca a partida espera o início ou a continuação. */
export function WaitingForHost({ hostNickname, simulationName }: WaitingForHostProps) {
  return (
    <div className="flex items-center justify-center gap-2 rounded-[10px] bg-background px-4 py-3.5 text-muted-foreground">
      <Clock className="size-4" />
      {simulationName ? `Esperando ${hostNickname} continuar ${simulationName}` : `Esperando ${hostNickname} iniciar`}
    </div>
  );
}
