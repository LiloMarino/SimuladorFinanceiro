import { InfoHint } from "@/shared/components/info-hint";
import { PlayerAvatar } from "@/shared/components/player-avatar";
import { StackedBar } from "@/shared/components/stacked-bar";
import { Badge } from "@/shared/components/ui/badge";
import { playerColorStyle } from "@/shared/lib/player-colors";
import { displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import { missingText, participation, voteShares, type AssemblyCurrent } from "../lib/fund-assembly";

type Voter = AssemblyCurrent["voters"][number];
type AutoVote = NonNullable<AssemblyCurrent["bots"]>;

const STANCE_BADGE = {
  favor: { variant: "success", label: "a favor" },
  against: { variant: "destructive", label: "contra" },
  abstain: { variant: "secondary", label: "não votou" },
} as const;

/** Quem tem cotas e para onde elas vão hoje: a linha de cada cotista jogador. */
function VoterRow({ voter, managerVotes }: { voter: Voter; managerVotes: boolean }) {
  // Na fusão o gestor vota como qualquer cotista; nas outras pautas a cota dele conta contra
  const countsAgainst = voter.is_manager && !managerVotes;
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
        {voter.is_manager && <span className="ml-1.5 text-xs font-normal text-muted-foreground">gestor</span>}
      </span>
      <span className="font-mono text-muted-foreground">{displayQuantity(voter.quotas)}</span>
      <span className="w-14 text-right font-mono text-muted-foreground">{displayPercent(voter.share, 1)}</span>
      <Badge variant={badge.variant} size="tag" className="w-20">
        {countsAgainst ? "conta contra" : badge.label}
      </Badge>
    </li>
  );
}

type AutoVoteRowProps = { label: string; bot: boolean; vote: AutoVote };

/** Bots cotistas ou o formador de mercado: as cotas do grupo e o lado em que ele vota pelo desempenho. */
function AutoVoteRow({ label, bot, vote }: AutoVoteRowProps) {
  const badge = STANCE_BADGE[vote.stance];
  return (
    <li className="flex items-center gap-2.5 border-t border-muted py-2 text-[13px] first:border-t-0">
      <PlayerAvatar nickname={label} bot={bot} size="sm" />
      <span className="min-w-0 flex-1 truncate font-medium" title={label}>
        {label}
      </span>
      <span className="font-mono text-muted-foreground">{displayQuantity(vote.quotas)}</span>
      <span className="w-14 text-right font-mono text-muted-foreground">{displayPercent(vote.share, 1)}</span>
      <Badge variant={badge.variant} size="tag" className="w-20">
        {badge.label}
      </Badge>
    </li>
  );
}

/** Os bots e o formador de mercado votam o aumento de taxa pelo desempenho da gestora; a dica diz a regra. */
function AutoVoteHint() {
  return (
    <InfoHint label="Como os bots e o formador de mercado votam">
      Os bots e o formador de mercado votam a favor quando a gestora rendeu acima do CDI nos últimos 6 meses (126
      pregões), contra quando não.
    </InfoHint>
  );
}

type AssemblyScoreboardProps = { assembly: AssemblyCurrent; tally: NonNullable<AssemblyCurrent["tally"]> };

/** O placar ao vivo: o peso de cada lado entre as cotas que votaram, a participação e quem pesa quanto. */
export function AssemblyScoreboard({ assembly, tally }: AssemblyScoreboardProps) {
  const shares = voteShares(tally);
  const turnout = participation(tally, assembly.non_voting);
  const { bots, market } = assembly;
  const showBots = bots !== null && Number(bots.quotas) > 0;
  const showMarket = market !== null && Number(market.quotas) > 0;
  const autoVoting = bots !== null && market !== null;

  return (
    <div className="grid gap-3">
      <div className="flex flex-wrap items-center gap-x-6 gap-y-1 text-[13px]">
        <span>
          <b className="font-bold">A favor</b> {displayPercent(shares.favor, 1)} · {displayQuantity(tally.in_favor)}{" "}
          cotas
        </span>
        <span>
          <b className="font-bold">Contra</b> {displayPercent(shares.against, 1)} · {displayQuantity(tally.against)}{" "}
          cotas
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
        Votaram {displayQuantity(String(turnout.voted))} de {displayQuantity(String(turnout.eligible))} cotas com voto (
        {displayPercent(turnout.share, 1)}). {autoVoting ? "" : "O formador de mercado e os bots não votam. "}
        {missingText(tally, assembly.agenda)}
        {autoVoting && <AutoVoteHint />}
      </p>
      {(assembly.voters.length > 0 || showBots || showMarket) && (
        <ul className="grid">
          {assembly.voters.map((voter) => (
            <VoterRow key={voter.player_id} voter={voter} managerVotes={assembly.agenda === "MERGE"} />
          ))}
          {showBots && <AutoVoteRow label="Bots cotistas" bot vote={bots} />}
          {showMarket && <AutoVoteRow label="Formador de mercado" bot={false} vote={market} />}
        </ul>
      )}
    </div>
  );
}
