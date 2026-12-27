import { Megaphone, ShoppingCart } from "lucide-react";
import type { ReactNode } from "react";
import { MetricLabel } from "@/shared/components/metric-hint";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent } from "@/shared/components/ui/card";
import { Progress } from "@/shared/components/ui/progress";
import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayIsoDate, displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";
import { preferenceLeftOf } from "../lib/preference";
import { capitalize, type VentureWords } from "../lib/words";

type IssuanceCardProps = {
  words: VentureWords;
  issuance: NonNullable<FundDetails["issuance"]>;
  preferenceMetric: MetricInfo;
  /** Abre o diálogo de compra da preferência */
  onBuyPreference: () => void;
  /** O que só quem emite mostra enquanto a emissão corre */
  footer?: ReactNode;
};

/** Resumo da emissão: o que já foi vendido e os prazos; a compra da preferência é do diálogo. */
export function IssuanceCard({ words, issuance, preferenceMetric, onBuyPreference, footer }: IssuanceCardProps) {
  const { units, holders } = words;
  const closed = issuance.closed_on !== null;
  const preference = issuance.phase === "preference";
  const quotas = Number(issuance.quotas);
  const sold = Number(issuance.sold);
  const rightsLeft = preferenceLeftOf(issuance);

  return (
    <Card variant={closed ? "default" : "info"}>
      <CardContent>
        <div className="grid gap-3">
          {/* Título */}
          <div className="flex flex-wrap items-center gap-2.5">
            <Megaphone className="size-4 text-primary" />
            <b className="text-[15px] font-semibold">
              {closed ? `Emissão de ${units} encerrada` : `Emissão de ${units} em andamento`}
            </b>
            <Badge variant={closed ? "secondary" : "success"} size="tag">
              {closed
                ? `em ${displayIsoDate(issuance.closed_on ?? issuance.ends_on)}`
                : preference
                  ? `preferência dos ${holders}`
                  : "sobra aberta a todos"}
            </Badge>
          </div>

          {/* Vendidas e prazos */}
          <Progress
            value={quotas > 0 ? (sold / quotas) * 100 : 0}
            aria-label={`${capitalize(units)} vendidas na emissão`}
          />
          <p className="text-[13px] text-muted-foreground">
            <b className="font-mono font-semibold text-foreground">{displayQuantity(issuance.sold)}</b> de{" "}
            {displayQuantity(issuance.quotas)} {units} vendidas a {displayMoney(issuance.price)} cada, somando{" "}
            {displayMoney(issuance.raised)}
            {!closed &&
              (preference ? (
                <>
                  . A preferência vai até {displayIsoDate(issuance.preference_ends_on)} e a sobra, até{" "}
                  {displayIsoDate(issuance.ends_on)}.
                </>
              ) : (
                <>. A sobra vai até {displayIsoDate(issuance.ends_on)}: compre pelo livro de ofertas, ao preço fixo.</>
              ))}
          </p>

          {/* Preferência do jogador */}
          {rightsLeft > 0 && (
            <div className="flex flex-wrap items-center justify-between gap-3 text-[13px]">
              <p>
                <MetricLabel metric={preferenceMetric} />:{" "}
                <b className="font-mono font-semibold">{displayQuantity(String(rightsLeft))}</b> {units}
              </p>
              <Button variant={words.tone} size="sm" onClick={onBuyPreference}>
                <ShoppingCart />
                Comprar com preferência
              </Button>
            </div>
          )}

          {!closed && footer}
        </div>
      </CardContent>
    </Card>
  );
}
