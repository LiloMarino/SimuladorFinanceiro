import type { ShareDialog } from "@/features/ventures/components/share-actions";
import type { BankShares } from "@/types";
import { BankBuybackDialog } from "./bank-buyback-dialog";
import { BankIssuanceDialog } from "./bank-issuance-dialog";
import { BankOfferDialog } from "./bank-offer-dialog";
import { BankPreferenceDialog } from "./bank-preference-dialog";

export type ShareDialogName = ShareDialog | "preference";

type BankShareDialogsProps = {
  shares: BankShares;
  /** Só o dono abre capital, emite e recompra */
  owner: boolean;
  open: ShareDialogName | null;
  onClose: () => void;
};

/** Os diálogos das ações do banco, um aberto por vez. */
export function BankShareDialogs({ shares, owner, open, onClose }: BankShareDialogsProps) {
  const toggle = (next: boolean) => {
    if (!next) onClose();
  };

  return (
    <>
      {owner && (
        <>
          <BankOfferDialog open={open === "offer"} onOpenChange={toggle} shares={shares} />
          <BankIssuanceDialog open={open === "issuance"} onOpenChange={toggle} shares={shares} />
          <BankBuybackDialog open={open === "buyback"} onOpenChange={toggle} shares={shares} />
        </>
      )}
      <BankPreferenceDialog open={open === "preference"} onOpenChange={toggle} shares={shares} />
    </>
  );
}
