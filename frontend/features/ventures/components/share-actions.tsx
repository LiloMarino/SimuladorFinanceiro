import { ArrowLeftRight, Coins, Megaphone, Undo2 } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { ActionGroup } from "@/shared/components/action-card";
import { ActionRow } from "@/shared/components/action-row";
import { displayIsoDate, displayMoney } from "@/shared/lib/utils/display";
import { frozenNotice, holdingText, type VentureShares } from "../lib/share-rules";
import { capitalize, type ShareWords } from "../lib/words";

export type ShareDialog = "offer" | "issuance" | "buyback";

const offerOpen = (shares: VentureShares) => shares.listed_on !== null && shares.offer_closed_on === null;

type TradeRowProps = { words: ShareWords; shares: VentureShares; primary: boolean };

/** A linha que leva ao livro da ação, ou diz por que ela ainda não está lá. */
export function TradeRow({ words, shares, primary }: TradeRowProps) {
  const navigate = useNavigate();
  const offering = offerOpen(shares);
  const price = shares.offer_price === null ? "—" : displayMoney(shares.offer_price);

  return (
    <ActionRow
      tone={words.tone}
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

/** O que quem não é dono faz com as ações. */
export function InvestorActions({ words, shares }: { words: ShareWords; shares: VentureShares }) {
  return (
    <ActionGroup
      title={Number(shares.my_quotas) > 0 ? "Como acionista" : "Como investidor"}
      subtitle={holdingText(words, shares)}
    >
      <TradeRow words={words} shares={shares} primary />
    </ActionGroup>
  );
}

type CapitalRowsProps = {
  words: ShareWords;
  shares: VentureShares;
  onOpen: (dialog: ShareDialog) => void;
  closingOffer: boolean;
  onCloseOffer: () => void;
  /** Por que o caixa não deixa recomprar nada hoje */
  noRoomReason: string;
  /** O que abrir o capital faz além de pôr o dinheiro no caixa: ", e a Basileia sobe" */
  offerEffect?: string;
  /** O que a emissão tem de próprio, depois da regra da preferência */
  issuanceNote?: string;
  /** Antes da bolsa, emitir e recomprar aparecem trancados */
  lockedPreview?: boolean;
};

/** As ações do dono sobre o capital: abrir, encerrar a oferta, emitir e recomprar. */
export function CapitalRows({
  words,
  shares,
  onOpen,
  closingOffer,
  onCloseOffer,
  noRoomReason,
  offerEffect = "",
  issuanceNote,
  lockedPreview = false,
}: CapitalRowsProps) {
  const frozen = shares.frozen_until
    ? `Você governa o país. ${frozenNotice(shares.frozen_until, words).detail}`
    : undefined;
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
  const buybackText = `${capitalize(words.theEntity)} compra as próprias ações com o caixa d${words.pronoun}.`;

  if (shares.listed_on === null) {
    return (
      <>
        <ActionRow
          tone={words.tone}
          icon={Megaphone}
          title="Abrir o capital"
          description={`Ações novas à venda por ${shares.rules.offer_sessions} pregões, ao patrimônio por ação de hoje. O dinheiro entra no caixa e no patrimônio no mesmo dia${offerEffect}.`}
          actionLabel="Abrir o capital"
          onAction={() => onOpen("offer")}
          blockedReason={frozen}
          primary
        />
        {lockedPreview && (
          <>
            <ActionRow
              tone={words.tone}
              icon={Coins}
              title="Emitir ações"
              description="Levanta capital vendendo ações novas, primeiro a quem já tem."
              actionLabel="Emitir ações"
              onAction={() => onOpen("issuance")}
              blockedReason="Só depois de abrir o capital"
            />
            <ActionRow
              tone={words.tone}
              icon={Undo2}
              title="Recompra de ações"
              description={buybackText}
              actionLabel="Recomprar"
              onAction={() => onOpen("buyback")}
              blockedReason="Só depois de abrir o capital"
            />
          </>
        )}
      </>
    );
  }

  return (
    <>
      {offering && (
        <ActionRow
          tone={words.tone}
          icon={Megaphone}
          title="Encerrar a oferta"
          description="Fecha a oferta pública agora, com o que já foi vendido."
          actionLabel="Encerrar a oferta"
          onAction={onCloseOffer}
          blockedReason={frozen ?? (closingOffer ? "Encerrando a oferta" : undefined)}
        />
      )}
      <ActionRow
        tone={words.tone}
        icon={Coins}
        title="Emitir ações"
        description={`Levanta capital: quem tem ação compra primeiro, ao patrimônio por ação de hoje, e a sobra abre a todos.${issuanceNote ? ` ${issuanceNote}` : ""}`}
        actionLabel="Emitir ações"
        onAction={() => onOpen("issuance")}
        blockedReason={frozen ?? busy ?? (voting ? "Há uma assembleia em votação" : undefined)}
      />
      <ActionRow
        tone={words.tone}
        icon={Undo2}
        title="Recompra de ações"
        description={`${buybackText} Hoje ${words.pronoun} pode gastar até ${displayMoney(shares.buyback_room)}.`}
        actionLabel="Recomprar"
        onAction={() => onOpen("buyback")}
        blockedReason={frozen ?? busy ?? (Number(shares.buyback_room) <= 0 ? noRoomReason : undefined)}
      />
    </>
  );
}
