import { useState } from "react";
import { BuybackCard } from "@/features/ventures/components/buyback-card";
import { IssuanceCard } from "@/features/ventures/components/issuance-card";
import { OfferCard } from "@/features/ventures/components/offer-card";
import { CardState } from "@/shared/components/card-state";
import { Skeleton } from "@/shared/components/ui/skeleton";
import type { BankShares } from "@/types";
import { useCancelBankBuyback } from "../../hooks/mutations/useCancelBankBuyback";
import { useBankShares } from "../../hooks/queries/useBankShares";
import { BANK_PREFERENCE_RIGHT } from "../../lib/bank-share-metrics";
import { BANK_WORDS } from "../../lib/bank-words";
import { BankAssembly } from "../shares/bank-assembly";
import { BankBuybackDialog } from "../shares/bank-buyback-dialog";
import { BankIssuanceDialog } from "../shares/bank-issuance-dialog";
import { BankOfferDialog } from "../shares/bank-offer-dialog";
import { BankPreferenceDialog } from "../shares/bank-preference-dialog";
import { InvestorActions, OwnerActions, type ShareDialog } from "../shares/share-actions";
import { ShareHoldersCard } from "../shares/share-holders-card";
import { SharePriceCard } from "../shares/share-price-card";

type SharesContentProps = { shares: BankShares; playerId: number };

function SharesContent({ shares, playerId }: SharesContentProps) {
  const [dialog, setDialog] = useState<ShareDialog | "preference" | null>(null);
  const cancelBuyback = useCancelBankBuyback(shares.id);
  const owner = shares.owner_player_id === playerId;
  const decides = owner && shares.frozen_until === null;
  const offering = shares.listed_on !== null && shares.offer_closed_on === null;
  const toggle = (name: ShareDialog | "preference") => (open: boolean) => setDialog(open ? name : null);
  const buybackOpen = shares.buyback?.state === "open";

  return (
    <div className="grid gap-5 pt-3">
      <SharePriceCard shares={shares} />

      {/* Oferta, emissão e recompra */}
      {shares.listed_on !== null && (
        <OfferCard words={BANK_WORDS} offer={shares} open={offering} sessions={shares.rules.offer_sessions} />
      )}
      {shares.issuance && (
        <IssuanceCard
          words={BANK_WORDS}
          issuance={shares.issuance}
          preferenceMetric={BANK_PREFERENCE_RIGHT}
          onBuyPreference={() => setDialog("preference")}
        />
      )}
      {shares.buyback && (
        <BuybackCard
          words={BANK_WORDS}
          buyback={shares.buyback}
          onCancel={decides ? () => cancelBuyback.mutate() : undefined}
          pending={cancelBuyback.isPending}
        />
      )}

      {/* O que cada um faz e quem são os acionistas */}
      <div className="grid items-start gap-5 xl:grid-cols-2">
        {owner ? <OwnerActions shares={shares} onOpen={setDialog} /> : <InvestorActions shares={shares} />}
        <ShareHoldersCard shares={shares} />
      </div>

      {shares.listed_on !== null && (
        <BankAssembly
          shares={shares}
          playerId={playerId}
          onDefend={decides && !offering && !buybackOpen ? () => setDialog("buyback") : null}
        />
      )}

      {owner && (
        <>
          <BankOfferDialog open={dialog === "offer"} onOpenChange={toggle("offer")} shares={shares} />
          <BankIssuanceDialog open={dialog === "issuance"} onOpenChange={toggle("issuance")} shares={shares} />
          <BankBuybackDialog open={dialog === "buyback"} onOpenChange={toggle("buyback")} shares={shares} />
        </>
      )}
      <BankPreferenceDialog open={dialog === "preference"} onOpenChange={toggle("preference")} shares={shares} />
    </div>
  );
}

/** As ações do banco na bolsa: o preço, os acionistas, o que o dono emite e recompra e a assembleia. */
export function SharesTab({ bankId, playerId }: { bankId: number; playerId: number }) {
  const { data: shares, error, refetch } = useBankShares(bankId);

  if (!shares) {
    return (
      <CardState
        bare
        label="Carregando as ações"
        error={error}
        onRetry={() => void refetch()}
        errorTitle="Não deu para carregar as ações"
      >
        <Skeleton className="h-32" />
        <Skeleton className="h-72" />
      </CardState>
    );
  }

  return <SharesContent shares={shares} playerId={playerId} />;
}
