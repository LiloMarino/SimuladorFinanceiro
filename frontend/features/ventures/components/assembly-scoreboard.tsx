import type { ReactNode } from "react";
import { PlayerAvatar } from "@/shared/components/player-avatar";
import { StackedBar } from "@/shared/components/stacked-bar";
import { Badge } from "@/shared/components/ui/badge";
import { playerColorStyle } from "@/shared/lib/player-colors";
import { displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import { participation, STANCE_BADGE, voteShares, type AssemblyTally, type AssemblyVoter } from "../lib/assembly";
import type { VentureWords } from "../lib/words";

type VoterRowProps = { voter: AssemblyVoter; chief: string; chiefVotes: boolean };

/** A linha de um jogador que tem partes: quanto pesa e para onde o voto dele vai hoje. */
function VoterRow({ voter, chief, chiefVotes }: VoterRowProps) {
  // Onde quem comanda não vota, as partes dele contam contra
  const countsAgainst = voter.is_manager && !chiefVotes;
  const badge = countsAgainst ? STANCE_BADGE.against : STANCE_BADGE[voter.stance];
  return (
    <li className="flex items-center gap-2.5 border-t border-muted py-2 text-[13px] first:border-t-0">
      <PlayerAvatar nickname={voter.nickname} {...(voter.color ? { color: voter.color } : {})} size="sm" />
      <span
        className="min-w-0 flex-1 truncate font-medium"
        style={voter.color ? { color: playerColorStyle(voter.color).background } : undefined}
        title={voter.nickname}
      >
        {voter.nickname}
        {voter.is_manager && <span className="ml-1.5 text-xs font-normal text-muted-foreground">{chief}</span>}
      </span>
      <span className="font-mono text-muted-foreground">{displayQuantity(voter.quotas)}</span>
      <span className="w-14 text-right font-mono text-muted-foreground">{displayPercent(voter.share, 1)}</span>
      <Badge variant={badge.variant} size="tag" className="w-20">
        {countsAgainst ? "conta contra" : badge.label}
      </Badge>
    </li>
  );
}

type AssemblyScoreboardProps = {
  words: VentureWords;
  tally: AssemblyTally;
  /** A parte da abstenção que nunca vota */
  nonVoting: string;
  voters: AssemblyVoter[];
  /** A pauta em que quem comanda vota como os outros */
  chiefVotes?: boolean;
  /** Frase antes do que falta para vencer */
  note?: string;
  missing: string;
  /** Linhas de quem vota em bloco, depois dos jogadores */
  blocks?: ReactNode;
  hint?: ReactNode;
};

/** O placar ao vivo: o peso de cada lado entre as partes que votaram, a participação e quem pesa quanto. */
export function AssemblyScoreboard({
  words,
  tally,
  nonVoting,
  voters,
  chiefVotes = false,
  note = "",
  missing,
  blocks,
  hint,
}: AssemblyScoreboardProps) {
  const { units, chief } = words;
  const shares = voteShares(tally);
  const turnout = participation(tally, nonVoting);

  return (
    <div className="grid gap-3">
      <div className="flex flex-wrap items-center gap-x-6 gap-y-1 text-[13px]">
        <span>
          <b className="font-bold">A favor</b> {displayPercent(shares.favor, 1)} · {displayQuantity(tally.in_favor)}{" "}
          {units}
        </span>
        <span>
          <b className="font-bold">Contra</b> {displayPercent(shares.against, 1)} · {displayQuantity(tally.against)}{" "}
          {units}
        </span>
      </div>
      <StackedBar
        size="lg"
        segments={[
          { key: "favor", fraction: shares.favor, color: "bg-success" },
          { key: "against", fraction: shares.against, color: "bg-destructive" },
        ]}
      />
      <p className="text-xs text-muted-foreground">
        Votaram {displayQuantity(String(turnout.voted))} de {displayQuantity(String(turnout.eligible))} {units} com voto
        ({displayPercent(turnout.share, 1)}). {note}
        {missing}
        {hint}
      </p>
      {(voters.length > 0 || Boolean(blocks)) && (
        <ul className="grid">
          {voters.map((voter) => (
            <VoterRow key={voter.player_id} voter={voter} chief={chief} chiefVotes={chiefVotes} />
          ))}
          {blocks}
        </ul>
      )}
    </div>
  );
}
