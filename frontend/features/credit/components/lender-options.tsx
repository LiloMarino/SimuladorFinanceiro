import { ChevronDown } from "lucide-react";
import { useState } from "react";
import { ExpansionEmblem } from "@/shared/components/expansion-emblem";
import { Badge } from "@/shared/components/ui/badge";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/shared/components/ui/collapsible";
import { Field, FieldContent, FieldLabel, FieldTitle } from "@/shared/components/ui/field";
import { RadioGroup, RadioGroupItem } from "@/shared/components/ui/radio-group";
import { displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { LoanQuote } from "@/types";
import { offerHighlight } from "../lib/loan-offers";

const HOUSE = "house";

type Offers = LoanQuote["offers"];

const nameOf = (offer: Offers[number]) => offer.lender ?? "Crédito comum";

type LenderOptionsProps = {
  offers: Offers;
  /** A oferta escolhida para o pedido */
  chosen: Offers[number];
  onSelect: (bankId: number | null) => void;
};

/** Onde pegar: a oferta escolhida numa linha, que abre para comparar o crédito comum e o dos bancos da sala. */
export function LenderOptions({ offers, chosen, onSelect }: LenderOptionsProps) {
  const [open, setOpen] = useState(false);
  const highlight = offerHighlight(chosen, offers);

  return (
    <div className="grid gap-2">
      <span id="loan-lender" className="text-sm font-medium">
        Onde pegar
      </span>
      <Collapsible open={open} onOpenChange={setOpen}>
        <CollapsibleTrigger variant="field">
          <span className="flex min-w-0 flex-1 flex-wrap items-center gap-x-2.5 gap-y-1">
            {chosen.bank_id !== null && <ExpansionEmblem expansion="bank" size="sm" />}
            <b className="font-semibold break-words">{nameOf(chosen)}</b>
            <span className="font-mono text-[13px]">{displayPercent(chosen.annual_rate)} ao ano</span>
            {highlight && (
              <Badge variant="success" size="tag">
                {highlight}
              </Badge>
            )}
          </span>
          <span className="text-[13px] whitespace-nowrap text-muted-foreground">comparar {offers.length}</span>
          <ChevronDown className="size-4 text-muted-foreground" aria-hidden />
        </CollapsibleTrigger>
        <CollapsibleContent className="mt-2">
          <OfferList
            offers={offers}
            chosen={chosen}
            onSelect={(bankId) => {
              onSelect(bankId);
              setOpen(false);
            }}
          />
        </CollapsibleContent>
      </Collapsible>
    </div>
  );
}

/** As ofertas, uma por linha, com o juro, o limite e o motivo de quem não atende o pedido. */
export function OfferList({ offers, chosen, onSelect }: LenderOptionsProps) {
  return (
    <div className="max-h-66 overflow-y-auto p-px">
      <RadioGroup
        aria-labelledby="loan-lender"
        value={chosen.bank_id === null ? HOUSE : String(chosen.bank_id)}
        onValueChange={(value) => onSelect(value === HOUSE ? null : Number(value))}
      >
        {offers.map((offer) => {
          const value = offer.bank_id === null ? HOUSE : String(offer.bank_id);
          // Sem limite nenhum a oferta está fechada para esta conta
          const closed = Number(offer.max_amount) <= 0;
          return (
            <FieldLabel key={value} htmlFor={`loan-lender-${value}`}>
              <Field orientation="horizontal" data-disabled={closed || undefined}>
                <RadioGroupItem id={`loan-lender-${value}`} value={value} disabled={closed} />
                <FieldContent className="min-w-0">
                  <FieldTitle className="flex-wrap">
                    {nameOf(offer)}
                    {offer.cheapest && (
                      <Badge variant="success" size="tag">
                        Mais barata
                      </Badge>
                    )}
                  </FieldTitle>
                  {offer.unavailable && <span className="text-xs font-medium text-warning">{offer.unavailable}</span>}
                </FieldContent>
                <span className="font-mono text-[13px] font-semibold whitespace-nowrap">
                  {displayPercent(offer.annual_rate)} ao ano
                </span>
                <span className="min-w-44 text-right font-mono text-[13px] whitespace-nowrap">
                  {closed ? displayMoney(0) : `até ${displayMoney(offer.max_amount)}`}
                </span>
              </Field>
            </FieldLabel>
          );
        })}
      </RadioGroup>
    </div>
  );
}
