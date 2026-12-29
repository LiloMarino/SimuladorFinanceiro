import { Users } from "lucide-react";
import { useState } from "react";
import { BuybackCard } from "@/features/ventures/components/buyback-card";
import { IssuanceCard } from "@/features/ventures/components/issuance-card";
import { OfferCard } from "@/features/ventures/components/offer-card";
import { ShareHoldersCard } from "@/features/ventures/components/share-holders-card";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Empty, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from "@/shared/components/ui/empty";
import { displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { CompanyPanel, CompanyShares } from "@/types";
import { useCancelCompanyBuyback } from "../../hooks/mutations/useCancelCompanyBuyback";
import { upcomingPlan } from "../../lib/company-plan";
import { COMPANY_PREFERENCE_RIGHT } from "../../lib/company-share-metrics";
import { COMPANY_WORDS } from "../../lib/company-words";
import { CompanyPreferenceDialog } from "../shares/company-preference-dialog";
import { CompanySharesGate } from "../shares/company-shares-gate";
import { SharePriceCard } from "../shares/share-price-card";

/** O lucro que vai aos acionistas; o dono vê também o quanto o plano separa e o último pagamento. */
function DividendsCard({ panel }: { panel: CompanyPanel | undefined }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Dividendos</CardTitle>
        <CardDescription>
          Todo mês o dono escolhe quanto do lucro é pago, e cada acionista recebe pela parte que tem.
        </CardDescription>
      </CardHeader>
      {panel && (
        <CardContent>
          <KeyValueRow label="Retirada do lucro no plano" value={displayPercent(upcomingPlan(panel).payout, 0)} />
          <KeyValueRow
            label="Pago no último mês"
            value={panel.last_month === null ? "—" : displayMoney(panel.last_month.payout)}
          />
        </CardContent>
      )}
    </Card>
  );
}

/** A empresa de capital fechado vista de fora: a conta das ações é do dono. */
function ClosedCapital() {
  return (
    <div className="pt-3">
      <Card>
        <CardContent>
          <Empty>
            <EmptyHeader>
              <EmptyMedia variant="muted">
                <Users />
              </EmptyMedia>
              <EmptyTitle>Capital fechado</EmptyTitle>
              <EmptyDescription>
                Todas as ações são do dono. Elas chegam à bolsa quando ele abre o capital.
              </EmptyDescription>
            </EmptyHeader>
          </Empty>
        </CardContent>
      </Card>
    </div>
  );
}

type HoldersProps = {
  shares: CompanyShares;
  playerId: number;
  /** O painel, só para o dono */
  panel: CompanyPanel | undefined;
};

function Holders({ shares, playerId, panel }: HoldersProps) {
  const [buying, setBuying] = useState(false);
  const cancelBuyback = useCancelCompanyBuyback(shares.id);
  const owner = shares.owner_player_id === playerId;
  const decides = owner && shares.frozen_until === null;
  const listed = shares.listed_on !== null;
  const offering = listed && shares.offer_closed_on === null;

  if (!owner && !listed) return <ClosedCapital />;

  return (
    <div className="grid gap-5 pt-3">
      <SharePriceCard shares={shares} />

      {/* Oferta, emissão e recompra */}
      {listed && (
        <OfferCard words={COMPANY_WORDS} offer={shares} open={offering} sessions={shares.rules.offer_sessions} />
      )}
      {shares.issuance && (
        <IssuanceCard
          words={COMPANY_WORDS}
          issuance={shares.issuance}
          preferenceMetric={COMPANY_PREFERENCE_RIGHT}
          onBuyPreference={() => setBuying(true)}
        />
      )}
      {shares.buyback && (
        <BuybackCard
          words={COMPANY_WORDS}
          buyback={shares.buyback}
          onCancel={decides ? () => cancelBuyback.mutate() : undefined}
          pending={cancelBuyback.isPending}
        />
      )}

      <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_340px]">
        <ShareHoldersCard shares={shares} currentPlayerId={playerId} />
        <DividendsCard panel={panel} />
      </div>
      <CompanyPreferenceDialog open={buying} onOpenChange={setBuying} shares={shares} />
    </div>
  );
}

type HoldersTabProps = {
  companyId: number;
  playerId: number;
  panel?: CompanyPanel;
};

/** Quem tem ações, o preço delas, o que está sendo vendido ou recomprado e os dividendos. */
export function HoldersTab({ companyId, playerId, panel }: HoldersTabProps) {
  return (
    <CompanySharesGate companyId={companyId}>
      {(shares) => <Holders shares={shares} playerId={playerId} panel={panel} />}
    </CompanySharesGate>
  );
}
