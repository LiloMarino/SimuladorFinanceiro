import type { ShareDialog } from "@/features/ventures/components/share-actions";
import type { CompanyShares } from "@/types";
import { CompanyBuybackDialog } from "./company-buyback-dialog";
import { CompanyIssuanceDialog } from "./company-issuance-dialog";
import { CompanyOfferDialog } from "./company-offer-dialog";
import { CompanyPreferenceDialog } from "./company-preference-dialog";

export type ShareDialogName = ShareDialog | "preference";

type CompanyShareDialogsProps = {
  shares: CompanyShares;
  /** Só o dono abre capital, emite e recompra */
  owner: boolean;
  open: ShareDialogName | null;
  onClose: () => void;
};

/** Os diálogos das ações da empresa, um aberto por vez. */
export function CompanyShareDialogs({ shares, owner, open, onClose }: CompanyShareDialogsProps) {
  const toggle = (next: boolean) => {
    if (!next) onClose();
  };

  return (
    <>
      {owner && (
        <>
          <CompanyOfferDialog open={open === "offer"} onOpenChange={toggle} shares={shares} />
          <CompanyIssuanceDialog open={open === "issuance"} onOpenChange={toggle} shares={shares} />
          <CompanyBuybackDialog open={open === "buyback"} onOpenChange={toggle} shares={shares} />
        </>
      )}
      <CompanyPreferenceDialog open={open === "preference"} onOpenChange={toggle} shares={shares} />
    </>
  );
}
