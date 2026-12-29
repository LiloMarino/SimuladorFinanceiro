import type { ReactNode } from "react";
import { CapitalRows, type ShareDialog, TradeRow } from "@/features/ventures/components/share-actions";
import { holdingText } from "@/features/ventures/lib/share-rules";
import { ActionGroup } from "@/shared/components/action-card";
import type { CompanyShares } from "@/types";
import { useCloseCompanyOffer } from "../../hooks/mutations/useCloseCompanyOffer";
import { COMPANY_WORDS } from "../../lib/company-words";

type CompanyCapitalRowsProps = { shares: CompanyShares; onOpen: (dialog: ShareDialog) => void };

/** O capital da empresa e, na bolsa, a ação dela. */
function CompanyCapitalRows({ shares, onOpen }: CompanyCapitalRowsProps) {
  const closeOffer = useCloseCompanyOffer(shares.id);

  return (
    <>
      <CapitalRows
        words={COMPANY_WORDS}
        shares={shares}
        onOpen={onOpen}
        closingOffer={closeOffer.isPending}
        onCloseOffer={() => closeOffer.mutate()}
        noRoomReason="Sem folga: o caixa da empresa não cobre a recompra"
        lockedPreview
      />
      {shares.listed_on !== null && <TradeRow words={COMPANY_WORDS} shares={shares} primary={false} />}
    </>
  );
}

type OwnerActionsProps = {
  /** Indefinido enquanto as ações carregam */
  shares: CompanyShares | undefined;
  onOpen: (dialog: ShareDialog) => void;
  /** A linha que abre o grupo e vale sem as ações: o aporte */
  lead: ReactNode;
};

/** O que só o dono faz: aportar, abrir o capital, encerrar a oferta, emitir e recomprar. */
export function OwnerActions({ shares, onOpen, lead }: OwnerActionsProps) {
  return (
    <ActionGroup
      title="Como dono"
      subtitle={shares ? holdingText(COMPANY_WORDS, shares) : "Carregando as ações da empresa"}
    >
      {lead}
      {shares && <CompanyCapitalRows shares={shares} onOpen={onOpen} />}
    </ActionGroup>
  );
}
