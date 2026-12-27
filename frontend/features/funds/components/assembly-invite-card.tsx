import { AssemblyInviteCard as VentureInviteCard } from "@/features/ventures/components/assembly-invite-card";
import { usePlayerId } from "@/shared/hooks/usePlayerId";
import { useAnswerAssemblyInvite } from "../hooks/mutations/useAnswerAssemblyInvite";
import { useCancelAssembly } from "../hooks/mutations/useCancelAssembly";
import { currentTitle, type AssemblyCurrent } from "../lib/fund-assembly";
import { FUND_WORDS } from "../lib/fund-words";

type AssemblyInviteCardProps = { fundId: number; assembly: AssemblyCurrent };

/** O convite da troca de gestor. */
export function AssemblyInviteCard({ fundId, assembly }: AssemblyInviteCardProps) {
  const playerId = usePlayerId();
  const answer = useAnswerAssemblyInvite(fundId);
  const cancel = useCancelAssembly(fundId);
  if (playerId === null) return null;

  return (
    <VentureInviteCard
      words={FUND_WORDS}
      title={currentTitle(assembly)}
      playerId={playerId}
      assembly={assembly}
      answering={answer.isPending}
      onAnswer={(accept) => answer.mutate(accept)}
      cancelling={cancel.isPending}
      onCancel={() => cancel.mutate()}
    />
  );
}
