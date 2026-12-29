import { Clock, Info, ShoppingCart } from "lucide-react";
import { ExpansionEmblem } from "@/shared/components/expansion-emblem";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Progress } from "@/shared/components/ui/progress";
import { displayMoney, displayNumericDayMonth, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import type { VentureOffers } from "@/types";
import { ISSUERS } from "../lib/issuers";
import { holdersBoughtPercent, preferenceCost, preferenceShare, sessionsLeftLabel } from "../lib/offers";

type PreferenceOfferRowProps = { offer: VentureOffers["preference"][number]; onBuy: () => void };

/** A preferência do sócio numa emissão: quanto ele pode comprar antes dos outros, a que preço, e como anda a compra dos sócios. */
export function PreferenceOfferRow({ offer, onBuy }: PreferenceOfferRowProps) {
  const endsOn = displayNumericDayMonth(offer.preference_ends_on);
  const { words, expansion, noun } = ISSUERS[offer.issuer_kind];

  return (
    <div className="grid grid-cols-[36px_minmax(0,1fr)_auto] items-center gap-x-3.5 gap-y-1.5 rounded-xl border border-border px-5 py-3.5">
      {/* Tipo */}
      <ExpansionEmblem className="row-span-5" expansion={expansion} />

      {/* Emissor e prazo */}
      <div className="col-start-2 flex flex-wrap items-center gap-2 font-semibold">
        {offer.name} · emissão de {displayQuantity(offer.issuance_quotas)} {words.units}
        <span className="text-xs font-normal text-muted-foreground">{noun}</span>
        <Badge variant="warning" size="tag">
          <Clock />
          Até {endsOn}
        </Badge>
      </div>
      <p className="col-start-2 text-[13px] text-muted-foreground">
        Você pode comprar até {displayQuantity(offer.my_left)} {words.units} a {displayMoney(offer.price)} antes de
        qualquer outro investidor: a mesma parte de {displayPercent(preferenceShare(offer), 1)} que você já tem. Custa
        até {displayMoney(preferenceCost(offer))}.
      </p>

      {/* Compra dos sócios */}
      <Progress
        className="col-start-2 max-w-140"
        size="md"
        indicatorTone={words.tone}
        value={holdersBoughtPercent(offer)}
        aria-label={`Parte da emissão já comprada pelos ${words.holders}`}
      />
      <p className="col-start-2 text-xs text-muted-foreground">
        {displayQuantity(offer.holders_bought)} de {displayQuantity(offer.issuance_quotas)} {words.units} já compradas
        pelos {words.holders} · {sessionsLeftLabel(offer.sessions_left)}
      </p>
      <p className="col-start-2 flex items-center gap-1.5 text-xs text-muted-foreground">
        <Info className="size-3.5 shrink-0" />
        Depois de {endsOn}, o que sobrar fica {offer.leftover_sessions} pregões aberto a qualquer investidor
      </p>

      {/* Compra */}
      <Button className="col-start-3 row-span-5 row-start-1" variant={words.tone} size="sm" onClick={onBuy}>
        <ShoppingCart />
        Comprar até {displayQuantity(offer.my_left)} {words.units}
      </Button>
    </div>
  );
}
