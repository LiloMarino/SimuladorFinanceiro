import { Gavel, Info, Lock } from "lucide-react";
import { useState } from "react";
import { AssemblyHistoryCard } from "@/features/ventures/components/assembly-history-card";
import { AssemblyInviteCard } from "@/features/ventures/components/assembly-invite-card";
import { AssemblyScoreboard } from "@/features/ventures/components/assembly-scoreboard";
import { AssemblyVoteCard } from "@/features/ventures/components/assembly-vote-card";
import { AssemblyVoteForm } from "@/features/ventures/components/assembly-vote-form";
import { ConveneDialog } from "@/features/ventures/components/convene-dialog";
import { missingVotesText, scoreText, type VentureAssemblyStatus } from "@/features/ventures/lib/assembly";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { useRoomPlayers } from "@/shared/hooks/queries/useRoomPlayers";
import { useAuth } from "@/shared/hooks/useAuth";
import type { CompanyShares } from "@/types";
import { useAnswerCompanyAssemblyInvite } from "../../hooks/mutations/useAnswerCompanyAssemblyInvite";
import { useCancelCompanyAssembly } from "../../hooks/mutations/useCancelCompanyAssembly";
import { useCastCompanyAssemblyVote } from "../../hooks/mutations/useCastCompanyAssemblyVote";
import { useConveneCompanyAssembly } from "../../hooks/mutations/useConveneCompanyAssembly";
import { useCompanies } from "../../hooks/queries/useCompanies";
import { conveneBlockReason } from "../../lib/company-shares";
import { COMPANY_WORDS } from "../../lib/company-words";

const voteTitle = (candidate: string | null) => `Trocar o dono por ${candidate ?? "outro jogador"}`;

type VoteProps = { shares: CompanyShares; playerId: number; assembly: VentureAssemblyStatus };

/** A votação aberta: o placar e o voto de quem tem ações. */
function VoteCard({ shares, playerId, assembly }: VoteProps) {
  const cast = useCastCompanyAssemblyVote(shares.id);
  const { tally, candidate_nickname: candidate } = assembly;
  const owner = playerId === shares.owner_player_id;

  return (
    <AssemblyVoteCard title={voteTitle(candidate)} playerId={playerId} assembly={assembly}>
      {tally && (
        <AssemblyScoreboard
          words={COMPANY_WORDS}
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
          words={COMPANY_WORDS}
          assemblyId={assembly.id}
          options={{
            favor: {
              title: "Trocar o dono",
              hint: `O comando da empresa passa a ${candidate ?? "quem foi indicado"}.`,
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

/** O convite ao indicado, que o aceita ou recusa. */
function InviteCard({ shares, playerId, assembly }: VoteProps) {
  const answer = useAnswerCompanyAssemblyInvite(shares.id);
  const cancel = useCancelCompanyAssembly(shares.id);

  return (
    <AssemblyInviteCard
      words={COMPANY_WORDS}
      title={voteTitle(assembly.candidate_nickname)}
      playerId={playerId}
      assembly={assembly}
      answering={answer.isPending}
      onAnswer={(accept) => answer.mutate(accept)}
      cancelling={cancel.isPending}
      onCancel={() => cancel.mutate()}
    />
  );
}

/** Convocar a troca de dono, com o motivo de quem não pode. */
function ConveneCard({ shares, onConvene }: { shares: CompanyShares; onConvene: () => void }) {
  const option = shares.assembly.options[0];
  const reason = conveneBlockReason(option, shares.assembly);

  return (
    <Card>
      <CardHeader>
        <CardTitle>Convocar uma votação</CardTitle>
        <CardDescription>Com 10% das ações, qualquer acionista pede a troca do dono</CardDescription>
      </CardHeader>
      <CardContent>
        <div className="flex flex-wrap items-center justify-between gap-3">
          {reason === null ? (
            <span className="text-xs text-muted-foreground">
              O indicado assume o plano, as fábricas, o aporte, a emissão e a recompra.
            </span>
          ) : (
            <Badge variant="note" size="note">
              <Lock aria-hidden />
              {reason}
            </Badge>
          )}
          <Button variant="company" size="sm" disabled={option?.can_convene !== true} onClick={onConvene}>
            Convocar
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}

type SwapDialogProps = { shares: CompanyShares; open: boolean; onOpenChange: (open: boolean) => void };

/** Quem assume a empresa: o próprio acionista ou um aliado, desde que não tenha empresa. */
function SwapDialog({ shares, open, onOpenChange }: SwapDialogProps) {
  const { user } = useAuth();
  const { data: players } = useRoomPlayers();
  const { data: room } = useCompanies();
  const convene = useConveneCompanyAssembly(shares.id);
  const companies = room?.companies ?? [];
  const owners = new Set(companies.map((company) => company.owner_nickname));
  const allies = (players ?? []).filter(
    (player) => player.bot === null && player.nickname !== user?.nickname && !owners.has(player.nickname),
  );

  return (
    <ConveneDialog
      open={open}
      onOpenChange={onOpenChange}
      words={COMPANY_WORDS}
      title={`Convocar assembleia da ${shares.name}`}
      description="Os acionistas votam por 5 pregões, com o placar à vista. Vence quem tiver mais ações entre os votantes, e o dono conta contra, sozinho, com as ações dele. Empate mantém o dono."
      label="Quem assume a empresa"
      fieldDescription="Quem convoca já entra com o voto a favor. Quem já tem uma empresa não pode assumir outra. Se a troca acontecer, o dono de hoje fica com as ações dele."
      note="Enquanto a assembleia durar, a empresa não emite ações. A recompra segue liberada e é a defesa do dono: as ações recompradas saem do total e do placar."
      requiredMessage="Escolha quem assume a empresa"
      selfAllowed={!companies.some((company) => company.is_mine)}
      allies={allies}
      pending={convene.isPending}
      onConvene={(candidate, done) => convene.mutate({ candidate_nickname: candidate }, { onSuccess: done })}
    />
  );
}

type CompanyAssemblyProps = {
  shares: CompanyShares;
  playerId: number;
  /** A recompra é a defesa do dono durante a votação; nulo quando ele não pode abrir uma */
  onDefend: (() => void) | null;
};

/** A assembleia que troca o dono: a regra, a votação em andamento, a convocação e o histórico. */
export function CompanyAssembly({ shares, playerId, onDefend }: CompanyAssemblyProps) {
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
          convoca; a votação dura 5 pregões e vence a maioria das ações que votaram. Empate, ou nenhum voto, mantém o
          dono. Quem assume fica com o comando inteiro, e quem sai continua com as ações.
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

      {current.map((assembly) =>
        assembly.status === "INVITED" ? (
          <InviteCard key={assembly.id} shares={shares} playerId={playerId} assembly={assembly} />
        ) : (
          <VoteCard key={assembly.id} shares={shares} playerId={playerId} assembly={assembly} />
        ),
      )}

      {!owner && current.length === 0 && <ConveneCard shares={shares} onConvene={() => setConveneOpen(true)} />}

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

      <SwapDialog shares={shares} open={conveneOpen} onOpenChange={setConveneOpen} />
    </div>
  );
}
