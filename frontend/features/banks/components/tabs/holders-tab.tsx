import { useState } from "react";
import { BuybackCard } from "@/features/ventures/components/buyback-card";
import { IssuanceCard } from "@/features/ventures/components/issuance-card";
import { OfferCard } from "@/features/ventures/components/offer-card";
import { ShareHoldersCard } from "@/features/ventures/components/share-holders-card";
import type { BankShares } from "@/types";
import { useCancelBankBuyback } from "../../hooks/mutations/useCancelBankBuyback";
import { BANK_PREFERENCE_RIGHT } from "../../lib/bank-share-metrics";
import { BANK_WORDS } from "../../lib/bank-words";
import { BankPreferenceDialog } from "../shares/bank-preference-dialog";
import { BankSharesGate } from "../shares/bank-shares-gate";
import { SharePriceCard } from "../shares/share-price-card";

type HoldersProps = { shares: BankShares; playerId: number };

function Holders({ shares, playerId }: HoldersProps) {
  const [buying, setBuying] = useState(false);
  const cancelBuyback = useCancelBankBuyback(shares.id);
  const decides = shares.owner_player_id === playerId && shares.frozen_until === null;
  const offering = shares.listed_on !== null && shares.offer_closed_on === null;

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
          onBuyPreference={() => setBuying(true)}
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

      <ShareHoldersCard shares={shares} currentPlayerId={playerId} />
      <BankPreferenceDialog open={buying} onOpenChange={setBuying} shares={shares} />
    </div>
  );
}

/** A ação do banco: o preço, o que está sendo emitido ou recomprado e quem são os acionistas. */
export function HoldersTab({ bankId, playerId }: { bankId: number; playerId: number }) {
  return <BankSharesGate bankId={bankId}>{(shares) => <Holders shares={shares} playerId={playerId} />}</BankSharesGate>;
}
