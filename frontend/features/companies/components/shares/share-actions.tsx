import { ArrowLeftRight, Coins, Megaphone, Undo2 } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { ActionGroup } from "@/shared/components/action-card";
import { ActionRow } from "@/shared/components/action-row";
import { displayIsoDate, displayMoney, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import type { CompanyShares } from "@/types";
import { useCloseCompanyOffer } from "../../hooks/mutations/useCloseCompanyOffer";
import { frozenNotice } from "../../lib/company-shares";

export type ShareDialog = "offer" | "issuance" | "buyback";

const offerOpen = (shares: CompanyShares) => shares.listed_on !== null && shares.offer_closed_on === null;

/** "Você tem 1.000 ações (100,0%)". */
function holding(shares: CompanyShares): string {
  const mine = Number(shares.my_quotas);
  if (mine === 0) return `Você ainda não tem ações da ${shares.name}`;
  const total = Number(shares.quotas);
  return `Você tem ${displayQuantity(shares.my_quotas)} ações (${displayPercent(total > 0 ? mine / total : 0, 1)})`;
}

/** A linha que leva ao livro da ação, ou diz por que ela ainda não está lá. */
function TradeRow({ shares, primary }: { shares: CompanyShares; primary: boolean }) {
  const navigate = useNavigate();
  const offering = offerOpen(shares);
  const price = shares.offer_price === null ? "—" : displayMoney(shares.offer_price);

  return (
    <ActionRow
      tone="company"
      icon={ArrowLeftRight}
      title={offering && primary ? "Comprar na oferta pública" : "Negociar a ação"}
      description={
        offering
          ? `A oferta vende ações a ${price}${shares.offer_ends_on ? ` até ${displayIsoDate(shares.offer_ends_on)}` : ""}.`
          : `Compre e venda ${shares.ticker} na bolsa${shares.price === null ? "" : `, a ${displayMoney(shares.price)} hoje`}.`
      }
      actionLabel={offering && primary ? "Comprar" : "Negociar"}
      onAction={() => void navigate(`/variable-income/${shares.ticker}`)}
      blockedReason={shares.listed_on === null ? "A ação chega à bolsa quando o dono abre o capital" : undefined}
      primary={primary}
    />
  );
}

/** O que quem não é dono faz com as ações da empresa. */
export function InvestorActions({ shares }: { shares: CompanyShares }) {
  return (
    <ActionGroup title={Number(shares.my_quotas) > 0 ? "Como acionista" : "Como investidor"} subtitle={holding(shares)}>
      <TradeRow shares={shares} primary />
    </ActionGroup>
  );
}

type OwnerActionsProps = {
  shares: CompanyShares;
  onOpen: (dialog: ShareDialog) => void;
  /** Por que o dono não decide agora, além de governar o país */
  lockReason?: string | undefined;
};

/** O que só o dono faz: abrir o capital, encerrar a oferta, emitir e recomprar. */
export function OwnerActions({ shares, onOpen, lockReason }: OwnerActionsProps) {
  const closeOffer = useCloseCompanyOffer(shares.id);
  const frozen =
    lockReason ??
    (shares.frozen_until ? `Você governa o país. ${frozenNotice(shares.frozen_until).detail}` : undefined);
  const offering = offerOpen(shares);
  const issuing = shares.issuance !== null && shares.issuance.closed_on === null;
  const buying = shares.buyback?.state === "open";
  const voting = shares.assembly.current.length > 0;
  const busy = offering
    ? "A oferta pública está aberta"
    : issuing
      ? "Já há uma emissão aberta"
      : buying
        ? "Há uma recompra em aberto"
        : undefined;

  return (
    <ActionGroup title="Como dono" subtitle={holding(shares)}>
      {shares.listed_on === null ? (
        <ActionRow
          tone="company"
          icon={Megaphone}
          title="Abrir o capital"
          description={`Ações novas à venda por ${shares.rules.offer_sessions} pregões, ao patrimônio por ação de hoje. O dinheiro entra no caixa e no patrimônio no mesmo dia.`}
          actionLabel="Abrir o capital"
          onAction={() => onOpen("offer")}
          blockedReason={frozen}
          primary
        />
      ) : (
        <>
          {offering && (
            <ActionRow
              tone="company"
              icon={Megaphone}
              title="Encerrar a oferta"
              description="Fecha a oferta pública agora, com o que já foi vendido."
              actionLabel="Encerrar a oferta"
              onAction={() => closeOffer.mutate()}
              blockedReason={frozen ?? (closeOffer.isPending ? "Encerrando a oferta" : undefined)}
            />
          )}
          <ActionRow
            tone="company"
            icon={Coins}
            title="Emitir ações"
            description="Levanta capital: quem tem ação compra primeiro, ao patrimônio por ação de hoje, e a sobra abre a todos."
            actionLabel="Emitir ações"
            onAction={() => onOpen("issuance")}
            blockedReason={frozen ?? busy ?? (voting ? "Há uma assembleia em votação" : undefined)}
          />
          <ActionRow
            tone="company"
            icon={Undo2}
            title="Recompra de ações"
            description={`A empresa compra as próprias ações com o caixa dela. Hoje ela pode gastar até ${displayMoney(shares.buyback_room)}.`}
            actionLabel="Recomprar"
            onAction={() => onOpen("buyback")}
            blockedReason={
              frozen ??
              busy ??
              (Number(shares.buyback_room) <= 0 ? "Sem folga: o caixa da empresa não cobre a recompra" : undefined)
            }
          />
        </>
      )}
      <TradeRow shares={shares} primary={false} />
    </ActionGroup>
  );
}
