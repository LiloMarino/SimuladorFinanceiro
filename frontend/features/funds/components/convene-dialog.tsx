import { ConveneDialog as VentureConveneDialog } from "@/features/ventures/components/convene-dialog";
import { useRoomPlayers } from "@/shared/hooks/queries/useRoomPlayers";
import { useAuth } from "@/shared/hooks/useAuth";
import { plural } from "@/shared/lib/strategy-orders";
import type { FundDetails } from "@/types";
import { useConveneAssembly } from "../hooks/mutations/useConveneAssembly";
import { FUND_WORDS } from "../lib/fund-words";

type ConveneDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  fundId: number;
  fundName: string;
  managerNickname: string | null;
  /** Pregões da votação */
  sessions: FundDetails["share_rules"]["assembly_sessions"];
  /** Pregões que o aliado indicado tem para aceitar */
  inviteSessions: FundDetails["share_rules"]["invite_sessions"];
};

/** A assembleia que troca o gestor da gestora. */
export function ConveneDialog({
  open,
  onOpenChange,
  fundId,
  fundName,
  managerNickname,
  sessions,
  inviteSessions,
}: ConveneDialogProps) {
  const { user } = useAuth();
  const { data: players } = useRoomPlayers();
  const convene = useConveneAssembly(fundId);
  const allies = (players ?? []).filter(
    (player) => player.bot === null && player.nickname !== user?.nickname && player.nickname !== managerNickname,
  );

  return (
    <VentureConveneDialog
      open={open}
      onOpenChange={onOpenChange}
      words={FUND_WORDS}
      title={`Convocar assembleia de ${fundName}`}
      description={`Os cotistas votam por ${plural(sessions, "pregão", "pregões")}, com o placar à vista. Vence quem tiver mais cotas entre os votantes, e o gestor conta contra, sozinho, com as cotas dele. Empate mantém o gestor.`}
      label="Quem assume a gestão"
      fieldDescription="Quem convoca já entra com o voto a favor. Se a troca acontecer, o gestor atual fica só como cotista e não pode fundar outra gestora por 6 meses."
      note="Enquanto a assembleia durar, a gestora não emite cotas. A recompra segue liberada e é a defesa do gestor: as cotas recompradas saem do total e do placar."
      requiredMessage="Escolha quem assume a gestão"
      inviteSessions={inviteSessions}
      selfAllowed
      allies={allies}
      pending={convene.isPending}
      onConvene={(candidate, done) => convene.mutate({ candidate_nickname: candidate }, { onSuccess: done })}
    />
  );
}
