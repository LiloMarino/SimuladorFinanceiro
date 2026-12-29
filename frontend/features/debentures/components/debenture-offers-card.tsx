import type { ReactNode } from "react";
import { Link } from "react-router-dom";
import { ShieldOff } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Empty, EmptyDescription, EmptyHeader, EmptyTitle } from "@/shared/components/ui/empty";
import {
  Table,
  TableBody,
  TableCell,
  TableEmptyRow,
  TableHead,
  TableHeader,
  TableRow,
} from "@/shared/components/ui/table";
import { CreditGradeMark } from "@/shared/components/credit-grade-mark";
import { MetricHint, MetricLabel } from "@/shared/components/metric-hint";
import { CREDIT_GRADE } from "@/shared/lib/debenture-metrics";
import { EQUIVALENT_TODAY } from "@/shared/lib/treasury-metrics";
import { displayTaxRange } from "@/shared/lib/income-tax";
import { displayIsoDate, displayMoneyCompact, displayPercent } from "@/shared/lib/utils/display";
import { timeToMaturity } from "@/features/fixed-income/lib/labels";
import type { DebentureOffer } from "@/types";
import { availableShare, debentureRateLabel, KIND_LABELS } from "../lib/debentures";

const COLUMNS = 7;

type DebentureOffersCardProps = {
  offers: DebentureOffer[];
  today: string | undefined;
  /** No lugar das linhas: o carregamento ou o erro da leitura */
  status?: ReactNode;
  onInvest: (offer: DebentureOffer) => void;
};

/** As debêntures à venda no mês: quem emitiu, a nota, a taxa, o prazo, o imposto e quanto resta. */
export function DebentureOffersCard({ offers, today, status, onInvest }: DebentureOffersCardProps) {
  return (
    <Card className="overflow-hidden">
      <CardHeader>
        <CardTitle>Debêntures à venda</CardTitle>
        <CardDescription>
          Comprar uma debênture é emprestar para uma empresa da bolsa: ela paga juro até o vencimento. Rende mais que um
          CDB porque a empresa pode não pagar.
        </CardDescription>
      </CardHeader>

      <CardContent>
        <Alert variant="warning" size="sm">
          <ShieldOff />
          <AlertTitle>Sem FGC</AlertTitle>
          <AlertDescription>
            Se a empresa der calote, ninguém garante o dinheiro: você recebe o que o acordo com os credores pagar.
          </AlertDescription>
        </Alert>
      </CardContent>

      <Table density="compact">
        <TableHeader>
          <TableRow>
            <TableHead>Empresa</TableHead>
            <TableHead>
              <MetricLabel metric={CREDIT_GRADE} />
            </TableHead>
            <TableHead>Taxa</TableHead>
            <TableHead>Vencimento</TableHead>
            <TableHead>IR</TableHead>
            <TableHead numeric>Resta</TableHead>
            <TableHead>
              <span className="sr-only">Investir</span>
            </TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {status ? (
            <TableEmptyRow colSpan={COLUMNS}>{status}</TableEmptyRow>
          ) : offers.length === 0 ? (
            <TableEmptyRow colSpan={COLUMNS}>
              <Empty>
                <EmptyHeader>
                  <EmptyTitle>Nenhuma debênture à venda agora</EmptyTitle>
                  <EmptyDescription>
                    As empresas emitem na virada do mês, e cada emissão sai da vitrine quando esgota.
                  </EmptyDescription>
                </EmptyHeader>
              </Empty>
            </TableEmptyRow>
          ) : (
            offers.map((offer) => (
              <OfferRow key={offer.asset_uuid} offer={offer} today={today} onInvest={() => onInvest(offer)} />
            ))
          )}
        </TableBody>
      </Table>
    </Card>
  );
}

function OfferRow({
  offer,
  today,
  onInvest,
}: {
  offer: DebentureOffer;
  today: string | undefined;
  onInvest: () => void;
}) {
  const soldOut = Number(offer.available) <= 0;
  return (
    <TableRow>
      <TableCell>
        <div className="grid gap-0.5">
          <span className="flex flex-wrap items-center gap-1.5 font-medium">
            {offer.issuer.name}
            {offer.kind === "INCENTIVIZED" && (
              <Badge variant="success" size="tag">
                {KIND_LABELS.INCENTIVIZED}
              </Badge>
            )}
          </span>
          <span className="text-xs text-muted-foreground">
            {offer.issuer.ticker ? (
              <Link
                to={`/variable-income/${offer.issuer.ticker}`}
                className="font-mono font-medium text-primary hover:text-primary-hover"
              >
                {offer.issuer.ticker}
              </Link>
            ) : (
              "empresa de jogador"
            )}{" "}
            · à venda até {displayIsoDate(offer.offered_until)}
          </span>
        </div>
      </TableCell>
      <TableCell>
        <CreditGradeMark grade={offer.grade} size="sm" />
      </TableCell>
      <TableCell>
        <div className="grid">
          <span className="font-mono">{debentureRateLabel(offer.rate_index, offer.spread)}</span>
          {offer.effective_annual_rate !== null && (
            <span className="inline-flex items-center gap-1 text-xs text-muted-foreground">
              equivale a {displayPercent(offer.effective_annual_rate)} hoje
              <MetricHint metric={EQUIVALENT_TODAY} />
            </span>
          )}
        </div>
      </TableCell>
      <TableCell>
        <div className="grid">
          <span className="font-mono">{displayIsoDate(offer.maturity_date)}</span>
          {today && <span className="text-xs text-muted-foreground">{timeToMaturity(offer.maturity_date, today)}</span>}
        </div>
      </TableCell>
      <TableCell>
        {Number(offer.income_tax_rate_at_maturity) === 0 ? (
          <Badge variant="success">Isenta</Badge>
        ) : (
          <Badge variant="secondary">
            {displayTaxRange(offer.income_tax_rate_at_start, offer.income_tax_rate_at_maturity)}
          </Badge>
        )}
      </TableCell>
      <TableCell numeric>
        <div className="grid justify-items-end gap-1">
          <span className="font-mono">{displayMoneyCompact(offer.available)}</span>
          <span className="h-1 w-16 overflow-hidden rounded-full bg-muted" aria-hidden>
            <span className="block h-full bg-primary" style={{ width: `${availableShare(offer) * 100}%` }} />
          </span>
          <span className="text-xs text-muted-foreground">de {displayMoneyCompact(offer.volume)}</span>
        </div>
      </TableCell>
      <TableCell className="text-right">
        <Button variant="outline" size="sm" disabled={soldOut} onClick={onInvest}>
          {soldOut ? "Esgotada" : "Investir"}
        </Button>
      </TableCell>
    </TableRow>
  );
}
