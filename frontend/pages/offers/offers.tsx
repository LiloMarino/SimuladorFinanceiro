import { useState } from "react";
import { Clock, History, Info, Megaphone } from "lucide-react";
import { ErrorState } from "@/shared/components/error-state";
import { ExpansionEmblem } from "@/shared/components/expansion-emblem";
import { Card } from "@/shared/components/ui/card";
import { Empty, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from "@/shared/components/ui/empty";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { useSimulationState } from "@/shared/hooks/queries/useSimulationState";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import usePageLabel from "@/shared/hooks/usePageLabel";
import { useSimulation } from "@/shared/hooks/useSimulation";
import { enabledVentureKinds } from "@/shared/lib/venture-kinds";
import type { VentureOffers } from "@/types";
import { ClosedOffersTable } from "./components/closed-offers-table";
import { OfferPreferenceDialog } from "./components/offer-preference-dialog";
import { OpenOfferCard, type OfferWallet } from "./components/open-offer-card";
import { OffersSection } from "./components/offers-section";
import { PreferenceOfferRow } from "./components/preference-offer-row";
import { useVentureOffers } from "./hooks/queries/useVentureOffers";
import {
  holderLabel,
  holdersLabel,
  ISSUERS,
  offersDescription,
  oneIssuerLabel,
  paperLabel,
  type IssuerKind,
} from "./lib/issuers";

type KindFilter = IssuerKind | "all";

/** Quem compra: a conta em uso, com o caixa dela quando já chegou. */
function useOfferWallet(): OfferWallet {
  const { fund, switchAccount } = useActiveAccount();
  // O estado da partida traz o caixa pessoal; o de uma gestora vem na conta dela
  const { data: state } = useSimulationState();
  const cash = fund?.cash ?? state?.cash;
  return {
    account: fund,
    cash: cash === undefined ? null : Number(cash),
    onUsePersonal: () => switchAccount(null),
  };
}

function OffersSkeleton() {
  return (
    <Card aria-busy="true" aria-label="Carregando as ofertas">
      <Skeleton className="h-4.5 w-50" />
      <Skeleton className="h-45" />
    </Card>
  );
}

function OpenOffersEmpty({ kinds }: { kinds: IssuerKind[] }) {
  return (
    <Card>
      <Empty>
        <EmptyHeader>
          <EmptyMedia variant="muted">
            <Megaphone />
          </EmptyMedia>
          <EmptyTitle>Nenhuma oferta aberta agora</EmptyTitle>
          <EmptyDescription>
            Quando {oneIssuerLabel(kinds)} abrir oferta ou emissão, ela aparece aqui e sai no jornal. As encerradas
            seguem logo abaixo.
          </EmptyDescription>
        </EmptyHeader>
      </Empty>
    </Card>
  );
}

type OffersBodyProps = {
  offers: VentureOffers;
  /** Os tipos à vista: os ligados na partida, ou só o escolhido no filtro */
  kinds: IssuerKind[];
};

/** As ofertas já carregadas, em três blocos: a preferência de quem consulta, as abertas a todos e as encerradas. */
function OffersBody({ offers, kinds }: OffersBodyProps) {
  const wallet = useOfferWallet();
  // A emissão cuja preferência o diálogo de compra mostra; sem ela, o diálogo não existe
  const [buying, setBuying] = useState<VentureOffers["preference"][number] | null>(null);
  const shown = (item: { issuer_kind: IssuerKind }) => kinds.includes(item.issuer_kind);
  const preference = offers.preference.filter(shown);
  const open = offers.open.filter(shown);
  const closed = offers.closed.filter(shown);

  return (
    <>
      {/* Sua preferência */}
      {preference.length > 0 && (
        <OffersSection
          icon={Clock}
          tone="warning"
          title="Sua preferência"
          count={preference.length}
          hint={`Na emissão, quem já é ${holderLabel(kinds)} compra primeiro, até a parte que tem.`}
        >
          <div className="grid gap-4 px-5">
            {preference.map((offer) => (
              <PreferenceOfferRow
                key={`${offer.issuer_kind}-${offer.issuer_id}`}
                offer={offer}
                onBuy={() => setBuying(offer)}
              />
            ))}
          </div>
        </OffersSection>
      )}

      {buying !== null && <OfferPreferenceDialog offer={buying} onClose={() => setBuying(null)} />}

      {/* Abertas a qualquer investidor */}
      {open.length > 0 ? (
        <OffersSection
          icon={Megaphone}
          tone="info"
          title="Abertas a qualquer investidor"
          count={open.length}
          hint="Oferta pública inicial e sobra de emissão."
        >
          <div className="grid gap-4 px-5">
            {open.map((offer) => (
              <OpenOfferCard
                key={`${offer.issuer_kind}-${offer.issuer_id}-${offer.kind}`}
                offer={offer}
                wallet={wallet}
              />
            ))}
            <p className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <Info className="size-3.5 shrink-0" />A sobra de uma emissão, depois da preferência dos{" "}
              {holdersLabel(kinds)}, também aparece aqui
            </p>
          </div>
        </OffersSection>
      ) : (
        <OpenOffersEmpty kinds={kinds} />
      )}

      {/* Encerradas */}
      {closed.length > 0 && (
        <OffersSection
          icon={History}
          tone="muted"
          title="Encerradas"
          count={closed.length}
          hint={`Quanto ${paperLabel(kinds)} vale hoje no mercado, perto do preço que se pagou na oferta.`}
        >
          <ClosedOffersTable offers={closed} />
        </OffersSection>
      )}
    </>
  );
}

/** A página Ofertas públicas: as vendas de cotas e de ações novas das gestoras, dos bancos e das empresas, a preço fixo e por tempo limitado. */
export default function OffersPage() {
  usePageLabel("Ofertas públicas");
  const { data: offers, error, refetch } = useVentureOffers();
  const { simulation } = useSimulation();
  const [filter, setFilter] = useState<KindFilter>("all");
  const enabled = enabledVentureKinds(simulation?.simulation);
  const kinds = filter === "all" ? enabled : [filter];

  return (
    <>
      {/* Cabeçalho */}
      <header className="flex items-end justify-between gap-6">
        <div className="grid min-w-0 gap-1">
          <h1 className="text-2xl font-bold">Ofertas públicas</h1>
          <p className="text-[13px] text-muted-foreground">{offersDescription(enabled)}</p>
        </div>

        {/* Filtro por tipo */}
        {enabled.length > 1 && (
          <ToggleGroup
            variant="segmented"
            aria-label="Quem vende"
            value={[filter]}
            onValueChange={(values) => values[0] && setFilter(values[0] as KindFilter)}
          >
            <ToggleGroupItem value="all">Todas</ToggleGroupItem>
            {enabled.map((kind) => (
              <ToggleGroupItem
                key={kind}
                value={kind}
                leading={<ExpansionEmblem size="xs" expansion={ISSUERS[kind].expansion} />}
              >
                {ISSUERS[kind].plural}
              </ToggleGroupItem>
            ))}
          </ToggleGroup>
        )}
      </header>

      {offers ? (
        <OffersBody offers={offers} kinds={kinds} />
      ) : error ? (
        <Card>
          <ErrorState
            title="Não deu para carregar as ofertas"
            description="A conexão com a sala caiu. Compras já feitas seguem valendo."
            error={error}
            onRetry={() => void refetch()}
          />
        </Card>
      ) : (
        <OffersSkeleton />
      )}
    </>
  );
}
