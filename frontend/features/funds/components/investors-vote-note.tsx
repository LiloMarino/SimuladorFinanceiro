import { displayPercent } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";

type InvestorsVoteNoteProps = { vote: FundDetails["assembly"]["automatic_vote"] };

/** Como os bots e o formador de mercado votariam hoje na proposta do gestor, e por quê. */
export function InvestorsVoteNote({ vote }: InvestorsVoteNoteProps) {
  if (vote === null) {
    return <span className="mt-1.5 block">Quem gere não vota: a decisão é dos outros jogadores cotistas.</span>;
  }
  const favor = vote.stance === "favor";

  return (
    <span className="mt-1.5 block">
      Quem gere não vota. Os bots e o formador de mercado têm {displayPercent(vote.share, 1)} das cotas e hoje votariam{" "}
      <b className="font-semibold text-foreground">{favor ? "a favor" : "contra"}</b>, porque a gestora{" "}
      {favor ? "rendeu mais que o CDI" : "não rendeu mais que o CDI"} nos últimos 6 meses.
      {!favor && " Para passar, os outros jogadores precisam somar mais cotas a favor do que essas."}
    </span>
  );
}
