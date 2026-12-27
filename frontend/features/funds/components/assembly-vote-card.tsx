import { AssemblyVoteCard as VentureVoteCard } from "@/features/ventures/components/assembly-vote-card";
import { usePlayerId } from "@/shared/hooks/usePlayerId";
import type { FundDetails } from "@/types";
import { currentTitle, type AssemblyCurrent } from "../lib/fund-assembly";
import { AssemblyMergeDetails } from "./assembly-merge-details";
import { AssemblyScoreboard } from "./assembly-scoreboard";
import { AssemblyVoteForm } from "./assembly-vote-form";

type AssemblyVoteCardProps = { fund: FundDetails; assembly: AssemblyCurrent };

/** A votação aberta de uma pauta: o placar ao vivo e, a quem tem cotas, o voto. */
export function AssemblyVoteCard({ fund, assembly }: AssemblyVoteCardProps) {
  const playerId = usePlayerId();
  const { tally } = assembly;
  if (playerId === null || tally === null) return null;

  const operatorOnProposal =
    (assembly.agenda === "FEE_INCREASE" || assembly.agenda === "RISK_TYPE_CHANGE") &&
    !assembly.can_vote &&
    fund.my_role !== "viewer";

  return (
    <VentureVoteCard title={currentTitle(assembly)} playerId={playerId} assembly={assembly}>
      <AssemblyScoreboard assembly={assembly} tally={tally} />
      {assembly.merge !== null && <AssemblyMergeDetails merge={assembly.merge} />}
      {assembly.can_vote && (
        <AssemblyVoteForm fundId={fund.id} assembly={assembly} myQuotas={fund.assembly.my_quotas} />
      )}
      {operatorOnProposal && (
        <p className="text-xs text-muted-foreground">
          O gestor e os co-gestores não votam{" "}
          {assembly.agenda === "FEE_INCREASE" ? "o aumento da própria taxa" : "a troca de tipo da própria gestora"}: o
          placar conta só as cotas dos outros cotistas.
        </p>
      )}
    </VentureVoteCard>
  );
}
