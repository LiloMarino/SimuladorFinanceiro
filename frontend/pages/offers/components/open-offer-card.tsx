import type { ReactNode } from "react";
import { Info, Megaphone, ShoppingCart, TriangleAlert } from "lucide-react";
import { Link } from "react-router-dom";
import { ExpansionEmblem } from "@/shared/components/expansion-emblem";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Progress } from "@/shared/components/ui/progress";
import { isSovereignAccount } from "@/shared/lib/active-account";
import { displayMoney, displayNumericDayMonth, displayQuantity } from "@/shared/lib/utils/display";
import type { FundAccount, VentureOffers } from "@/types";
import { ISSUERS } from "../lib/issuers";
import {
  cashFallsShort,
  cashQuotas,
  feesText,
  isSoldOut,
  openOfferBadge,
  openOfferDeadline,
  soldPercent,
} from "../lib/offers";

type OpenOffer = VentureOffers["open"][number];

/** A conta com que o jogador compra na renda variável. */
export type OfferWallet = {
  /** A conta em uso quando não é a pessoal: uma gestora ou o Fundo Soberano */
  account: FundAccount | null;
  /** O caixa da conta em uso; nulo enquanto não chegou */
  cash: number | null;
  onUsePersonal: () => void;
};

/** Por que a conta em uso não compra deste emissor; nulo quando ela compra. A gestora não compra cota de gestora, e o Fundo Soberano compra só ações e cotas de gestora. */
function accountBlock(account: OfferWallet["account"], kind: OpenOffer["issuer_kind"]): string | null {
  if (account === null) return null;
  if (isSovereignAccount(account)) {
    return kind === "fund"
      ? null
      : "O Fundo Soberano não compra ação de banco nem de empresa. Volte para a carteira pessoal para comprar.";
  }
  return kind === "fund" ? "As cotas entram e saem da sua carteira pessoal. Volte para ela para comprar." : null;
}

/** De quem é o caixa que paga a compra. */
function cashOwner(account: OfferWallet["account"]): string {
  if (account === null) return "Seu caixa";
  return isSovereignAccount(account) ? "O caixa do Fundo Soberano" : `O caixa da ${account.name}`;
}

function Figure({ label, value, note }: { label: string; value: string; note: string }) {
  return (
    <div className="grid gap-1 border-l border-border px-4 py-3.5 first:border-l-0">
      <span className="text-xs font-medium text-muted-foreground">{label}</span>
      <span className="font-mono text-[22px] font-semibold">{value}</span>
      <span className="text-xs text-muted-foreground">{note}</span>
    </div>
  );
}

function Note({ children }: { children: ReactNode }) {
  return (
    <Badge variant="note" size="note">
      <Info />
      {children}
    </Badge>
  );
}

/** O texto do que aconteceu com a venda: a sobra depois da preferência ou a venda esgotada antes do prazo. */
function stateNote(offer: OpenOffer): string | null {
  const { words, of } = ISSUERS[offer.issuer_kind];
  if (isSoldOut(offer)) {
    const sold = `As ${displayQuantity(offer.quotas)} ${words.units} foram vendidas.`;
    return offer.kind === "initial"
      ? `${sold} A ${offer.ticker} passa a negociar na renda variável em ${displayNumericDayMonth(offer.ends_on)}.`
      : sold;
  }
  if (offer.kind === "leftover" && offer.preference_ends_on !== null && offer.preference_bought !== null) {
    return `Os ${words.holders} ${of} ${offer.name} tiveram a preferência até ${displayNumericDayMonth(offer.preference_ends_on)} e compraram ${displayQuantity(offer.preference_bought)} ${words.units}. A sobra vale para todos.`;
  }
  return null;
}

type OpenOfferCardProps = { offer: OpenOffer; wallet: OfferWallet };

/** Uma venda aberta a qualquer investidor: preço fixo, quanto resta, o prazo e os botões que levam à compra. */
export function OpenOfferCard({ offer, wallet }: OpenOfferCardProps) {
  const { words, expansion, noun, of, managedBy, path } = ISSUERS[offer.issuer_kind];
  const manager = offer.manager_nickname ? ` · ${managedBy} ${offer.manager_nickname}` : "";
  const debut = offer.kind === "initial" ? " · estreia na bolsa" : "";
  const note = stateNote(offer);
  const fees = feesText(offer);
  const block = accountBlock(wallet.account, offer.issuer_kind);
  const shortOfCash = block === null && wallet.cash !== null && cashFallsShort(offer, wallet.cash) ? wallet.cash : null;

  return (
    <div className="grid overflow-clip rounded-xl border border-border">
      {/* Emissor e etapa */}
      <div className="flex items-center gap-3 px-5 py-4">
        <ExpansionEmblem expansion={expansion} />
        <div className="grid min-w-0">
          <b className="font-semibold">{offer.name}</b>
          <span className="text-xs text-muted-foreground">
            {offer.ticker} · {noun}
            {manager}
            {debut}
          </span>
        </div>
        <Badge className="ml-auto" variant={isSoldOut(offer) ? "secondary" : "info"} size="tag">
          {!isSoldOut(offer) && offer.kind === "initial" && <Megaphone />}
          {openOfferBadge(offer)}
        </Badge>
      </div>

      {/* Preço, o que resta e o prazo */}
      <div className="grid grid-cols-3 border-t border-border">
        <Figure label={`Preço fixo por ${words.unit}`} value={displayMoney(offer.price)} note="o mesmo para todos" />
        <Figure
          label="Ainda à venda"
          value={displayQuantity(offer.remaining)}
          note={`de ${displayQuantity(offer.quotas)} ${words.units}`}
        />
        <Figure label="Vai até" value={displayNumericDayMonth(offer.ends_on)} note={openOfferDeadline(offer)} />
      </div>

      <div className="grid gap-3 px-5 pt-4 pb-4">
        <Progress
          size="md"
          indicatorTone={words.tone}
          value={soldPercent(offer)}
          aria-label="Parte da venda já comprada"
        />
        {fees !== null && <p className="text-xs text-muted-foreground">{fees}</p>}
        {note !== null &&
          (isSoldOut(offer) ? <Note>{note}</Note> : <p className="text-xs text-muted-foreground">{note}</p>)}
        {block !== null && <Note>{block}</Note>}
        {shortOfCash !== null && (
          <Alert variant="warning">
            <TriangleAlert />
            <AlertTitle>
              {cashOwner(wallet.account)} compra até{" "}
              {displayQuantity(String(cashQuotas(shortOfCash, Number(offer.price), Number(offer.remaining))))}{" "}
              {words.units} {of} {offer.name}.
            </AlertTitle>
            <AlertDescription>
              A quantidade da boleta para nesse número; vender outro ativo libera mais.
            </AlertDescription>
          </Alert>
        )}
      </div>

      {/* Ações */}
      <div className="flex flex-wrap justify-end gap-2 border-t border-border px-5 py-3">
        {block !== null && (
          <Button variant="outline" size="sm" onClick={wallet.onUsePersonal}>
            Voltar para a carteira pessoal
          </Button>
        )}
        <Button variant="outline" size="sm" nativeButton={false} render={<Link to={`${path}/${offer.issuer_id}`} />}>
          Ver {words.theEntity}
        </Button>
        <Button
          variant={words.tone}
          size="sm"
          nativeButton={false}
          render={<Link to={`/variable-income/${offer.ticker}`} />}
        >
          <ShoppingCart />
          Comprar na oferta
        </Button>
      </div>
    </div>
  );
}
