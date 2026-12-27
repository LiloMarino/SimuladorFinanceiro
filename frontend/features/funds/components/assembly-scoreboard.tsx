import { AssemblyScoreboard as VentureScoreboard } from "@/features/ventures/components/assembly-scoreboard";
import { STANCE_BADGE } from "@/features/ventures/lib/assembly";
import { InfoHint } from "@/shared/components/info-hint";
import { PlayerAvatar } from "@/shared/components/player-avatar";
import { Badge } from "@/shared/components/ui/badge";
import { displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import { missingText, type AssemblyCurrent } from "../lib/fund-assembly";
import { FUND_WORDS } from "../lib/fund-words";

type AutoVote = NonNullable<AssemblyCurrent["bots"]>;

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

/** O placar da assembleia da gestora, com os bots e o formador de mercado onde eles votam. */
export function AssemblyScoreboard({ assembly, tally }: AssemblyScoreboardProps) {
  const { bots, market } = assembly;
  const showBots = bots !== null && Number(bots.quotas) > 0;
  const showMarket = market !== null && Number(market.quotas) > 0;
  const autoVoting = bots !== null && market !== null;

  return (
    <VentureScoreboard
      words={FUND_WORDS}
      tally={tally}
      nonVoting={assembly.non_voting}
      voters={assembly.voters}
      chiefVotes={assembly.agenda === "MERGE"}
      note={autoVoting ? "" : "O formador de mercado e os bots não votam. "}
      missing={missingText(tally, assembly.agenda)}
      hint={autoVoting && <AutoVoteHint />}
      blocks={
        (showBots || showMarket) && (
          <>
            {showBots && <AutoVoteRow label="Bots cotistas" bot vote={bots} />}
            {showMarket && <AutoVoteRow label="Formador de mercado" bot={false} vote={market} />}
          </>
        )
      }
    />
  );
}
