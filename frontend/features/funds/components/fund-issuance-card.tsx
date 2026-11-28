import { Megaphone, ShoppingCart } from "lucide-react";
import { MetricLabel } from "@/shared/components/metric-hint";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent } from "@/shared/components/ui/card";
import { Progress } from "@/shared/components/ui/progress";
import { PREFERENCE_RIGHT } from "@/shared/lib/fund-metrics";
import { displayIsoDate, displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";
import { preferenceLeftOf } from "../lib/fund-pending";
import { IssuanceEstimate } from "./issuance-estimate";

type FundIssuanceCardProps = {
  fund: FundDetails;
  /** Abre o diálogo de compra da preferência */
  onBuyPreference: () => void;
};

/** Resumo da emissão: o que já foi vendido, os prazos e a captação estimada; a compra da preferência é do diálogo. */
export function FundIssuanceCard({ fund, onBuyPreference }: FundIssuanceCardProps) {
  const issuance = fund.issuance;
  if (issuance === null) return null;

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
              {closed ? "Emissão de cotas encerrada" : "Emissão de cotas em andamento"}
            </b>
            <Badge variant={closed ? "secondary" : "success"} size="tag">
              {closed
                ? `em ${displayIsoDate(issuance.closed_on ?? issuance.ends_on)}`
                : preference
                  ? "preferência dos cotistas"
                  : "sobra aberta a todos"}
            </Badge>
          </div>

          {/* Vendidas e prazos */}
          <Progress value={quotas > 0 ? (sold / quotas) * 100 : 0} aria-label="Cotas vendidas na emissão" />
          <p className="text-[13px] text-muted-foreground">
            <b className="font-mono font-semibold text-foreground">{displayQuantity(issuance.sold)}</b> de{" "}
            {displayQuantity(issuance.quotas)} cotas vendidas a {displayMoney(issuance.price)} cada, somando{" "}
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
                <MetricLabel metric={PREFERENCE_RIGHT} />:{" "}
                <b className="font-mono font-semibold">{displayQuantity(String(rightsLeft))}</b> cotas
              </p>
              <Button variant="fund" size="sm" onClick={onBuyPreference}>
                <ShoppingCart />
                Comprar com preferência
              </Button>
            </div>
          )}

          {/* Captação estimada */}
          {!closed && issuance.estimate && (
            <div className="border-t pt-3 text-[13px]">
              <IssuanceEstimate
                estimate={issuance.estimate}
                decidesAt={`no último pregão da sobra, em ${displayIsoDate(issuance.ends_on)}`}
              />
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
