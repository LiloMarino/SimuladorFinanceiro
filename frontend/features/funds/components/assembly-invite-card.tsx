import { AssemblyInviteCard as VentureInviteCard } from "@/features/ventures/components/assembly-invite-card";
import { usePlayerId } from "@/shared/hooks/usePlayerId";
import type { FundDetails } from "@/types";
import { useAnswerAssemblyInvite } from "../hooks/mutations/useAnswerAssemblyInvite";
import { useCancelAssembly } from "../hooks/mutations/useCancelAssembly";
import { currentTitle, type AssemblyCurrent } from "../lib/fund-assembly";
import { FUND_WORDS } from "../lib/fund-words";

type AssemblyInviteCardProps = {
  fundId: number;
  assembly: AssemblyCurrent;
  /** Pregões da votação que o aceite abre */
  sessions: FundDetails["share_rules"]["assembly_sessions"];
};

/** O convite da troca de gestor. */
export function AssemblyInviteCard({ fundId, assembly, sessions }: AssemblyInviteCardProps) {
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
      sessions={sessions}
      answering={answer.isPending}
      onAnswer={(accept) => answer.mutate(accept)}
      cancelling={cancel.isPending}
      onCancel={() => cancel.mutate()}
    />
  );
}
