import { useState } from "react";
import { BuybackCard } from "@/features/ventures/components/buyback-card";
import { IssuanceCard } from "@/features/ventures/components/issuance-card";
import { OfferCard } from "@/features/ventures/components/offer-card";
import { CardState } from "@/shared/components/card-state";
import { Skeleton } from "@/shared/components/ui/skeleton";
import type { CompanyShares } from "@/types";
import { useCancelCompanyBuyback } from "../../hooks/mutations/useCancelCompanyBuyback";
import { useCompanyShares } from "../../hooks/queries/useCompanyShares";
import { COMPANY_PREFERENCE_RIGHT } from "../../lib/company-share-metrics";
import { COMPANY_WORDS } from "../../lib/company-words";
import { CaptureChoiceCard } from "../debt/capture-choice-card";
import { CompanyAssembly } from "../shares/company-assembly";
import { CompanyBuybackDialog } from "../shares/company-buyback-dialog";
import { CompanyIssuanceDialog } from "../shares/company-issuance-dialog";
import { CompanyOfferDialog } from "../shares/company-offer-dialog";
import { CompanyPreferenceDialog } from "../shares/company-preference-dialog";
import { InvestorActions, OwnerActions, type ShareDialog } from "../shares/share-actions";
import { ShareHoldersCard } from "../shares/share-holders-card";
import { SharePriceCard } from "../shares/share-price-card";

/** O que o dono vê no topo: a dívida ao lado dos sócios, antes de captar. */
type OwnerCapture = {
  /** O adicional sobre o CDI da nota de hoje; nulo enquanto a dívida carrega */
  spread: string | null;
  /** Leva à aba Dívida */
  onDebt: () => void;
  /** Por que o dono não decide agora; nulo quando decide */
  lockReason: string | null;
};

type SharesContentProps = { shares: CompanyShares; playerId: number; capture: OwnerCapture | undefined };

function SharesContent({ shares, playerId, capture }: SharesContentProps) {
  const [dialog, setDialog] = useState<ShareDialog | "preference" | null>(null);
  const cancelBuyback = useCancelCompanyBuyback(shares.id);
  const owner = shares.owner_player_id === playerId;
  const decides = owner && shares.frozen_until === null;
  const offering = shares.listed_on !== null && shares.offer_closed_on === null;
  const toggle = (name: ShareDialog | "preference") => (open: boolean) => setDialog(open ? name : null);
  const buybackOpen = shares.buyback?.state === "open";
  const issuing = shares.issuance !== null && shares.issuance.closed_on === null;

  return (
    <div className="grid gap-5 pt-3">
      {owner && capture && (
        <CaptureChoiceCard
          spread={capture.spread}
          listed={shares.listed_on !== null}
          onDebt={capture.onDebt}
          debtLabel="Ver a dívida"
          onShares={() => setDialog(shares.listed_on === null ? "offer" : "issuance")}
          sharesLabel={shares.listed_on === null ? "Abrir o capital" : "Emitir ações"}
          debtBlock={null}
          sharesBlock={
            capture.lockReason ??
            (offering ? "A oferta pública está aberta" : issuing ? "Já há uma emissão aberta" : null)
          }
        />
      )}

      <SharePriceCard shares={shares} />

      {/* Oferta, emissão e recompra */}
      {shares.listed_on !== null && (
        <OfferCard words={COMPANY_WORDS} offer={shares} open={offering} sessions={shares.rules.offer_sessions} />
      )}
      {shares.issuance && (
        <IssuanceCard
          words={COMPANY_WORDS}
          issuance={shares.issuance}
          preferenceMetric={COMPANY_PREFERENCE_RIGHT}
          onBuyPreference={() => setDialog("preference")}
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

      {/* O que cada um faz e quem são os acionistas */}
      <div className="grid items-start gap-5 xl:grid-cols-2">
        {owner ? (
          <OwnerActions shares={shares} onOpen={setDialog} lockReason={capture?.lockReason ?? undefined} />
        ) : (
          <InvestorActions shares={shares} />
        )}
        <ShareHoldersCard shares={shares} />
      </div>

      {shares.listed_on !== null && (
        <CompanyAssembly
          shares={shares}
          playerId={playerId}
          onDefend={decides && !offering && !buybackOpen ? () => setDialog("buyback") : null}
        />
      )}

      {owner && (
        <>
          <CompanyOfferDialog open={dialog === "offer"} onOpenChange={toggle("offer")} shares={shares} />
          <CompanyIssuanceDialog open={dialog === "issuance"} onOpenChange={toggle("issuance")} shares={shares} />
          <CompanyBuybackDialog open={dialog === "buyback"} onOpenChange={toggle("buyback")} shares={shares} />
        </>
      )}
      <CompanyPreferenceDialog open={dialog === "preference"} onOpenChange={toggle("preference")} shares={shares} />
    </div>
  );
}

/** As ações da empresa na bolsa: o preço, os acionistas, o que o dono emite e recompra e a assembleia. */
type SharesTabProps = {
  companyId: number;
  playerId: number;
  /** Só no painel do dono: a escolha entre dívida e sócios */
  capture?: OwnerCapture | undefined;
};

export function SharesTab({ companyId, playerId, capture }: SharesTabProps) {
  const { data: shares, error, refetch } = useCompanyShares(companyId);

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

  return <SharesContent shares={shares} playerId={playerId} capture={capture} />;
}
