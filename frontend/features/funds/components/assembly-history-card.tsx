import { AssemblyHistoryCard as VentureHistoryCard } from "@/features/ventures/components/assembly-history-card";
import { isApproved, resultScore, resultTitle, type AssemblyResult } from "../lib/fund-assembly";
import { rejectionNote } from "../lib/fund-merge";

type AssemblyHistoryCardProps = { history: AssemblyResult[] };

/** As votações concluídas da gestora. */
export function AssemblyHistoryCard({ history }: AssemblyHistoryCardProps) {
  return (
    <VentureHistoryCard
      rows={history.map((result) => ({
        id: result.id,
        title: resultTitle(result),
        convener: result.convener_nickname,
        startedOn: result.started_on,
        closedOn: result.closed_on,
        approved: isApproved(result),
        note: rejectionNote(result),
        score: resultScore(result),
      }))}
    />
  );
}
