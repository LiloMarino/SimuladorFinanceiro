import { ShareAssembly } from "@/features/ventures/components/share-assembly";
import { useBanks } from "@/shared/hooks/queries/useBanks";
import type { BankShares } from "@/types";
import { useAnswerBankAssemblyInvite } from "../../hooks/mutations/useAnswerBankAssemblyInvite";
import { useCancelBankAssembly } from "../../hooks/mutations/useCancelBankAssembly";
import { useCastBankAssemblyVote } from "../../hooks/mutations/useCastBankAssemblyVote";
import { useConveneBankAssembly } from "../../hooks/mutations/useConveneBankAssembly";
import { BANK_WORDS } from "../../lib/bank-words";

type BankAssemblyProps = {
  shares: BankShares;
  playerId: number;
  /** A recompra é a defesa do dono durante a votação; nulo quando ele não pode abrir uma */
  onDefend: (() => void) | null;
};

/** A assembleia do banco: quem pode assumir e o que passa ao novo dono. */
export function BankAssembly({ shares, playerId, onDefend }: BankAssemblyProps) {
  const { data: room } = useBanks();
  const banks = room?.banks ?? [];
  const actions = {
    convene: useConveneBankAssembly(shares.id),
    cast: useCastBankAssemblyVote(shares.id),
    answer: useAnswerBankAssemblyInvite(shares.id),
    cancel: useCancelBankAssembly(shares.id),
  };

  return (
    <ShareAssembly
      words={BANK_WORDS}
      shares={shares}
      playerId={playerId}
      onDefend={onDefend}
      duties="o crédito, a captação, os dividendos, o aporte, a emissão e a recompra"
      selfAllowed={!banks.some((bank) => bank.owner_player_id === playerId)}
      taken={banks.map((bank) => bank.owner)}
      actions={actions}
    />
  );
}
