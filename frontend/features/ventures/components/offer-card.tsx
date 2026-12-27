import { Megaphone } from "lucide-react";
import type { ReactNode } from "react";
import { PlayerAvatar } from "@/shared/components/player-avatar";
import { Badge } from "@/shared/components/ui/badge";
import { Card, CardContent } from "@/shared/components/ui/card";
import { Progress } from "@/shared/components/ui/progress";
import { displayIsoDate, displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";
import { capitalize, type VentureWords } from "../lib/words";

type OfferCardProps = {
  words: VentureWords;
  offer: Pick<
    FundDetails,
    | "offer_quotas"
    | "offer_sold"
    | "offer_price"
    | "offer_raised"
    | "offer_session"
    | "offer_ends_on"
    | "offer_closed_on"
    | "offer_buyers"
  >;
  /** A oferta em andamento; falso é a encerrada */
  open: boolean;
  /** Os pregões que a oferta dura */
  sessions: number;
  action?: ReactNode;
};

/** Cartão da oferta pública: em andamento (com as vendas até agora) ou encerrada (com o resultado). */
export function OfferCard({ words, offer, open, sessions, action }: OfferCardProps) {
  if (offer.offer_quotas === null) return null;

  const { units } = words;
  const offered = Number(offer.offer_quotas);
  const sold = Number(offer.offer_sold ?? 0);

  return (
    <Card variant={open ? "info" : "default"}>
      <CardContent>
        <div className="grid gap-3">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2.5">
              <Megaphone className="size-4 text-primary" />
              <b className="text-[15px] font-semibold">
                {open ? "Oferta pública em andamento" : "Oferta pública encerrada"}
              </b>
              <Badge variant={open ? "success" : "secondary"} size="tag">
                {open
                  ? `pregão ${offer.offer_session ?? 1} de ${sessions}`
                  : offer.offer_closed_on
                    ? `em ${displayIsoDate(offer.offer_closed_on)}`
                    : "encerrada"}
              </Badge>
            </div>
            {action}
          </div>
          <Progress
            value={offered > 0 ? (sold / offered) * 100 : 0}
            aria-label={`${capitalize(units)} vendidas na oferta`}
          />
          <p className="text-[13px] text-muted-foreground">
            <b className="font-mono font-semibold text-foreground">{displayQuantity(String(sold))}</b> de{" "}
            {displayQuantity(offer.offer_quotas)} {units} vendidas a{" "}
            {offer.offer_price === null ? "—" : displayMoney(offer.offer_price)} cada
            {offer.offer_raised !== null && <>, somando {displayMoney(offer.offer_raised)}</>}
            {open && offer.offer_ends_on && <>. Vai até {displayIsoDate(offer.offer_ends_on)}.</>}
          </p>
          {offer.offer_buyers && offer.offer_buyers.length > 0 && (
            <ul className="flex flex-wrap gap-x-4 gap-y-1.5">
              {offer.offer_buyers.map((buyer) => (
                <li
                  key={`${buyer.kind}-${buyer.player_id ?? buyer.nickname}`}
                  className="flex items-center gap-1.5 text-xs"
                >
                  <PlayerAvatar
                    nickname={buyer.nickname}
                    bot={buyer.kind !== "player"}
                    {...(buyer.color ? { color: buyer.color } : {})}
                    size="sm"
                  />
                  {buyer.nickname}
                  <span className="font-mono text-muted-foreground">{displayQuantity(buyer.quotas)}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
