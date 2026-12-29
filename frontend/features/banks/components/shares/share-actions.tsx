import type { ReactNode } from "react";
import { CapitalRows, type ShareDialog, TradeRow } from "@/features/ventures/components/share-actions";
import { holdingText } from "@/features/ventures/lib/share-rules";
import { ActionGroup } from "@/shared/components/action-card";
import type { BankShares } from "@/types";
import { useCloseBankOffer } from "../../hooks/mutations/useCloseBankOffer";
import { noBuybackRoom } from "../../lib/bank-shares-display";
import { BANK_WORDS } from "../../lib/bank-words";

type BankCapitalRowsProps = { shares: BankShares; onOpen: (dialog: ShareDialog) => void };

/** O capital do banco e, na bolsa, a ação dele. */
function BankCapitalRows({ shares, onOpen }: BankCapitalRowsProps) {
  const closeOffer = useCloseBankOffer(shares.id);

  return (
    <>
      <CapitalRows
        words={BANK_WORDS}
        shares={shares}
        onOpen={onOpen}
        closingOffer={closeOffer.isPending}
        onCloseOffer={() => closeOffer.mutate()}
        noRoomReason={noBuybackRoom(shares)}
        offerEffect=", e a Basileia sobe"
        issuanceNote="Vale também com a Basileia abaixo do mínimo."
        lockedPreview
      />
      {shares.listed_on !== null && <TradeRow words={BANK_WORDS} shares={shares} primary={false} />}
    </>
  );
}

type OwnerActionsProps = {
  /** Indefinido enquanto as ações carregam */
  shares: BankShares | undefined;
  onOpen: (dialog: ShareDialog) => void;
  /** A linha que abre o grupo e vale sem as ações: o aporte */
  lead: ReactNode;
};

/** O que só o dono faz no banco. */
export function OwnerActions({ shares, onOpen, lead }: OwnerActionsProps) {
  return (
    <ActionGroup title="Como dono" subtitle={shares ? holdingText(BANK_WORDS, shares) : "Carregando as ações do banco"}>
      {lead}
      {shares && <BankCapitalRows shares={shares} onOpen={onOpen} />}
    </ActionGroup>
  );
}
