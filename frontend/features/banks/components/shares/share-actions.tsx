import { ArrowLeftRight, Coins, Megaphone, Undo2 } from "lucide-react";
import type { ReactNode } from "react";
import { useNavigate } from "react-router-dom";
import { ActionGroup } from "@/shared/components/action-card";
import { ActionRow } from "@/shared/components/action-row";
import { displayIsoDate, displayMoney, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import type { BankShares } from "@/types";
import { useCloseBankOffer } from "../../hooks/mutations/useCloseBankOffer";
import { frozenNotice } from "../../lib/bank-freeze";

export type ShareDialog = "offer" | "issuance" | "buyback";

const offerOpen = (shares: BankShares) => shares.listed_on !== null && shares.offer_closed_on === null;

/** "Você tem 1.000 ações (100,0%)". */
function holding(shares: BankShares): string {
  const mine = Number(shares.my_quotas);
  if (mine === 0) return `Você ainda não tem ações do ${shares.name}`;
  const total = Number(shares.quotas);
  return `Você tem ${displayQuantity(shares.my_quotas)} ações (${displayPercent(total > 0 ? mine / total : 0, 1)})`;
}

/** A linha que leva ao livro da ação, ou diz por que ela ainda não está lá. */
function TradeRow({ shares, primary }: { shares: BankShares; primary: boolean }) {
  const navigate = useNavigate();
  const offering = offerOpen(shares);
  const price = shares.offer_price === null ? "—" : displayMoney(shares.offer_price);

  return (
    <ActionRow
      tone="bank"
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

/** O que quem não é dono faz com as ações do banco. */
export function InvestorActions({ shares }: { shares: BankShares }) {
  return (
    <ActionGroup title={Number(shares.my_quotas) > 0 ? "Como acionista" : "Como investidor"} subtitle={holding(shares)}>
      <TradeRow shares={shares} primary />
    </ActionGroup>
  );
}

type OwnerActionsProps = { shares: BankShares; onOpen: (dialog: ShareDialog) => void };

/** As ações do dono sobre o capital: abrir, encerrar a oferta, emitir e recomprar. */
function CapitalRows({ shares, onOpen }: OwnerActionsProps) {
  const closeOffer = useCloseBankOffer(shares.id);
  const frozen = shares.frozen_until ? `Você governa o país. ${frozenNotice(shares.frozen_until).detail}` : undefined;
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

  if (shares.listed_on === null) {
    return (
      <>
        <ActionRow
          tone="bank"
          icon={Megaphone}
          title="Abrir o capital"
          description={`Ações novas à venda por ${shares.rules.offer_sessions} pregões, ao patrimônio por ação de hoje. O dinheiro entra no caixa e no patrimônio no mesmo dia, e a Basileia sobe.`}
          actionLabel="Abrir o capital"
          onAction={() => onOpen("offer")}
          blockedReason={frozen}
          primary
        />
        <ActionRow
          tone="bank"
          icon={Coins}
          title="Emitir ações"
          description="Levanta capital vendendo ações novas, primeiro a quem já tem."
          actionLabel="Emitir ações"
          onAction={() => onOpen("issuance")}
          blockedReason="Só depois de abrir o capital"
        />
        <ActionRow
          tone="bank"
          icon={Undo2}
          title="Recompra de ações"
          description="O banco compra as próprias ações com o caixa dele."
          actionLabel="Recomprar"
          onAction={() => onOpen("buyback")}
          blockedReason="Só depois de abrir o capital"
        />
      </>
    );
  }

  return (
    <>
      {offering && (
        <ActionRow
          tone="bank"
          icon={Megaphone}
          title="Encerrar a oferta"
          description="Fecha a oferta pública agora, com o que já foi vendido."
          actionLabel="Encerrar a oferta"
          onAction={() => closeOffer.mutate()}
          blockedReason={frozen ?? (closeOffer.isPending ? "Encerrando a oferta" : undefined)}
        />
      )}
      <ActionRow
        tone="bank"
        icon={Coins}
        title="Emitir ações"
        description="Levanta capital: quem tem ação compra primeiro, ao patrimônio por ação de hoje, e a sobra abre a todos. Vale também com a Basileia abaixo do mínimo."
        actionLabel="Emitir ações"
        onAction={() => onOpen("issuance")}
        blockedReason={frozen ?? busy ?? (voting ? "Há uma assembleia em votação" : undefined)}
      />
      <ActionRow
        tone="bank"
        icon={Undo2}
        title="Recompra de ações"
        description={`O banco compra as próprias ações com o caixa dele. Hoje ele pode gastar até ${displayMoney(shares.buyback_room)}.`}
        actionLabel="Recomprar"
        onAction={() => onOpen("buyback")}
        blockedReason={
          frozen ??
          busy ??
          (Number(shares.buyback_room) <= 0
            ? "Sem folga: a Basileia precisa ficar no mínimo e o caixa guardado para saques e vencimentos não se gasta"
            : undefined)
        }
      />
      <TradeRow shares={shares} primary={false} />
    </>
  );
}

type OwnerGroupProps = {
  /** Indefinido enquanto as ações carregam */
  shares: BankShares | undefined;
  onOpen: (dialog: ShareDialog) => void;
  /** A linha que abre o grupo e vale sem as ações: o aporte */
  lead: ReactNode;
};

/** O que só o dono faz no banco. */
export function OwnerActions({ shares, onOpen, lead }: OwnerGroupProps) {
  return (
    <ActionGroup title="Como dono" subtitle={shares ? holding(shares) : "Carregando as ações do banco"}>
      {lead}
      {shares && <CapitalRows shares={shares} onOpen={onOpen} />}
    </ActionGroup>
  );
}
