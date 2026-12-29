import { CapitalRows, type ShareDialog, TradeRow } from "@/features/ventures/components/share-actions";
import { holdingText } from "@/features/ventures/lib/share-rules";
import { ActionGroup } from "@/shared/components/action-card";
import type { CompanyShares } from "@/types";
import { useCloseCompanyOffer } from "../../hooks/mutations/useCloseCompanyOffer";
import { COMPANY_WORDS } from "../../lib/company-words";

type OwnerActionsProps = {
  shares: CompanyShares;
  onOpen: (dialog: ShareDialog) => void;
};

/** O que só o dono faz: abrir o capital, encerrar a oferta, emitir e recomprar. */
export function OwnerActions({ shares, onOpen }: OwnerActionsProps) {
  const closeOffer = useCloseCompanyOffer(shares.id);

  return (
    <ActionGroup title="Como dono" subtitle={holdingText(COMPANY_WORDS, shares)}>
      <CapitalRows
        words={COMPANY_WORDS}
        shares={shares}
        onOpen={onOpen}
        closingOffer={closeOffer.isPending}
        onCloseOffer={() => closeOffer.mutate()}
        noRoomReason="Sem folga: o caixa da empresa não cobre a recompra"
      />
      <TradeRow words={COMPANY_WORDS} shares={shares} primary={false} />
    </ActionGroup>
  );
}
