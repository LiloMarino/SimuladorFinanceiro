import type { UseMutationResult } from "@tanstack/react-query";
import { Gavel, Info, Lock } from "lucide-react";
import { useState } from "react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { useRoomPlayers } from "@/shared/hooks/queries/useRoomPlayers";
import { useAuth } from "@/shared/hooks/useAuth";
import type ApiError from "@/shared/lib/models/ApiError";
import { plural } from "@/shared/lib/strategy-orders";
import type { FundAssemblyConveneRequest, FundAssemblyVoteRequest } from "@/types";
import { missingVotesText, scoreText, type VentureAssemblyStatus } from "../lib/assembly";
import { conveneBlockReason, type VentureShares } from "../lib/share-rules";
import { capitalize, type ShareWords } from "../lib/words";
import { AssemblyHistoryCard } from "./assembly-history-card";
import { AssemblyInviteCard } from "./assembly-invite-card";
import { AssemblyScoreboard } from "./assembly-scoreboard";
import { AssemblyVoteCard } from "./assembly-vote-card";
import { AssemblyVoteForm } from "./assembly-vote-form";
import { ConveneDialog } from "./convene-dialog";

type Action<T> = Pick<UseMutationResult<void, ApiError, T>, "isPending" | "mutate">;

type AssemblyActions = {
  convene: Action<FundAssemblyConveneRequest>;
  cast: Action<FundAssemblyVoteRequest>;
  answer: Action<boolean>;
  cancel: Action<void>;
};

const voteTitle = (candidate: string | null) => `Trocar o dono por ${candidate ?? "outro jogador"}`;

type VoteProps = {
  words: ShareWords;
  shares: VentureShares;
  playerId: number;
  assembly: VentureAssemblyStatus;
  cast: AssemblyActions["cast"];
};

/** A votação aberta: o placar e o voto de quem tem ações. */
function VoteCard({ words, shares, playerId, assembly, cast }: VoteProps) {
  const { tally, candidate_nickname: candidate } = assembly;
  const owner = playerId === shares.owner_player_id;

  return (
    <AssemblyVoteCard title={voteTitle(candidate)} playerId={playerId} assembly={assembly}>
      {tally && (
        <AssemblyScoreboard
          words={words}
          tally={tally}
          nonVoting={assembly.non_voting}
          voters={assembly.voters}
          note="O formador de mercado e os bots não votam. "
          missing={missingVotesText(tally, {
            unit: "ação",
            units: "ações",
            outcome: "o comando trocar",
            tie: "O empate mantém o dono.",
          })}
        />
      )}
      {assembly.can_vote && (
        <AssemblyVoteForm
          words={words}
          assemblyId={assembly.id}
          options={{
            favor: {
              title: "Trocar o dono",
              hint: `${capitalize(words.seat)} passa a ${candidate ?? "quem foi indicado"}.`,
            },
            against: { title: "Manter o dono", hint: `${shares.owner} segue no comando.` },
          }}
          myVote={assembly.my_vote}
          myQuotas={shares.my_quotas}
          pending={cast.isPending}
          onConfirm={(inFavor, done) =>
            cast.mutate({ agenda: assembly.agenda, in_favor: inFavor }, { onSuccess: done })
          }
        />
      )}
      {owner && <p className="text-xs text-muted-foreground">Você conta contra com as suas ações.</p>}
    </AssemblyVoteCard>
  );
}

type ConveneCardProps = {
  words: ShareWords;
  shares: VentureShares;
  duties: string;
  onConvene: () => void;
};

/** Convocar a troca de dono, com o motivo de quem não pode. */
function ConveneCard({ words, shares, duties, onConvene }: ConveneCardProps) {
  const option = shares.assembly.options[0];
  const reason = conveneBlockReason(option, shares.assembly, words);

  return (
    <Card>
      <CardHeader>
        <CardTitle>Convocar uma votação</CardTitle>
        <CardDescription>Com 10% das ações, qualquer acionista pede a troca do dono</CardDescription>
      </CardHeader>
      <CardContent>
        <div className="flex flex-wrap items-center justify-between gap-3">
          {reason === null ? (
            <span className="text-xs text-muted-foreground">O indicado assume {duties}.</span>
          ) : (
            <Badge variant="note" size="note">
              <Lock aria-hidden />
              {reason}
            </Badge>
          )}
          <Button variant={words.tone} size="sm" disabled={option?.can_convene !== true} onClick={onConvene}>
            Convocar
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}

type SwapDialogProps = {
  words: ShareWords;
  shares: VentureShares;
  selfAllowed: boolean;
  taken: string[];
  convene: AssemblyActions["convene"];
  open: boolean;
  onOpenChange: (open: boolean) => void;
};

/** Quem assume o comando: o próprio acionista ou um aliado, desde que não tenha outro. */
function SwapDialog({ words, shares, selfAllowed, taken, convene, open, onOpenChange }: SwapDialogProps) {
  const { user } = useAuth();
  const { data: players } = useRoomPlayers();
  const allies = (players ?? []).filter(
    (player) => player.bot === null && player.nickname !== user?.nickname && !taken.includes(player.nickname),
  );

  return (
    <ConveneDialog
      open={open}
      onOpenChange={onOpenChange}
      words={words}
      title={`Convocar assembleia ${words.of} ${shares.name}`}
      description={`Os acionistas votam por ${plural(shares.rules.assembly_sessions, "pregão", "pregões")}, com o placar à vista. Vence quem tiver mais ações entre os votantes, e o dono conta contra, sozinho, com as ações dele. Empate mantém o dono.`}
      label={`Quem assume ${words.theEntity}`}
      fieldDescription={`Quem convoca já entra com o voto a favor. ${words.oneEach} Se a troca acontecer, o dono de hoje fica com as ações dele.`}
      note={`Enquanto a assembleia durar, ${words.theEntity} não emite ações. A recompra segue liberada e é a defesa do dono: as ações recompradas saem do total e do placar.`}
      requiredMessage={`Escolha quem assume ${words.theEntity}`}
      inviteSessions={shares.rules.invite_sessions}
      selfAllowed={selfAllowed}
      allies={allies}
      pending={convene.isPending}
      onConvene={(candidate, done) => convene.mutate({ candidate_nickname: candidate }, { onSuccess: done })}
    />
  );
}

type ShareAssemblyProps = {
  words: ShareWords;
  shares: VentureShares;
  playerId: number;
  /** A recompra é a defesa do dono durante a votação; nulo quando ele não pode abrir uma */
  onDefend: (() => void) | null;
  /** O que passa a quem assume o comando */
  duties: string;
  /** Quem consulta pode indicar a si mesmo */
  selfAllowed: boolean;
  /** Quem já comanda um banco ou uma empresa, conforme o caso, e fica fora da indicação */
  taken: string[];
  actions: AssemblyActions;
};

/** A assembleia que troca o dono: a regra, a votação em andamento, a convocação e o histórico. */
export function ShareAssembly({
  words,
  shares,
  playerId,
  onDefend,
  duties,
  selfAllowed,
  taken,
  actions: { convene, cast, answer, cancel },
}: ShareAssemblyProps) {
  const [conveneOpen, setConveneOpen] = useState(false);
  const { current, history } = shares.assembly;
  const owner = playerId === shares.owner_player_id;

  return (
    <div className="grid gap-5">
      {/* Regra da assembleia */}
      <Alert variant="info">
        <Info />
        <AlertDescription>
          <b className="font-semibold">Como a assembleia troca o dono:</b> com 10% das ações, qualquer acionista
          convoca; a votação dura {plural(shares.rules.assembly_sessions, "pregão", "pregões")} e vence a maioria das
          ações que votaram. Empate, ou nenhum voto, mantém o dono. Quem assume fica com o comando inteiro, e quem sai
          continua com as ações.
        </AlertDescription>
      </Alert>

      {/* Defesa do dono durante a votação */}
      {owner && current.some((assembly) => assembly.status === "VOTING") && (
        <Alert variant="destructive">
          <Gavel />
          <AlertTitle>Há uma assembleia para tirar você do comando</AlertTitle>
          <AlertDescription>
            <div className="grid gap-3">
              <p>
                O voto pesa pelas ações no fechamento do último pregão. Recomprar ações dos outros acionistas tira o
                peso deles do placar.
              </p>
              {onDefend && (
                <div>
                  <Button variant="outline" size="sm" onClick={onDefend}>
                    Recomprar
                  </Button>
                </div>
              )}
            </div>
          </AlertDescription>
        </Alert>
      )}

      {/* A troca de dono é a única pauta: há no máximo uma assembleia aberta, e uma mutação de cada basta */}
      {current.map((assembly) =>
        assembly.status === "INVITED" ? (
          <AssemblyInviteCard
            key={assembly.id}
            words={words}
            title={voteTitle(assembly.candidate_nickname)}
            playerId={playerId}
            assembly={assembly}
            sessions={shares.rules.assembly_sessions}
            answering={answer.isPending}
            onAnswer={(accept) => answer.mutate(accept)}
            cancelling={cancel.isPending}
            onCancel={() => cancel.mutate()}
          />
        ) : (
          <VoteCard
            key={assembly.id}
            words={words}
            shares={shares}
            playerId={playerId}
            assembly={assembly}
            cast={cast}
          />
        ),
      )}

      {!owner && current.length === 0 && (
        <ConveneCard words={words} shares={shares} duties={duties} onConvene={() => setConveneOpen(true)} />
      )}

      {history.length > 0 && (
        <AssemblyHistoryCard
          rows={history.map((result) => ({
            id: result.id,
            title: voteTitle(result.candidate_nickname),
            convener: result.convener_nickname,
            startedOn: result.started_on,
            closedOn: result.closed_on,
            approved: result.status === "REPLACED",
            note: null,
            score: scoreText(result.tally),
          }))}
        />
      )}

      <SwapDialog
        words={words}
        shares={shares}
        selfAllowed={selfAllowed}
        taken={taken}
        convene={convene}
        open={conveneOpen}
        onOpenChange={setConveneOpen}
      />
    </div>
  );
}
