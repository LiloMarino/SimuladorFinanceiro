import { InfoHint } from "@/shared/components/info-hint";
import type { ReactNode } from "react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { MetricHint, MetricLabel } from "@/shared/components/metric-hint";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { isSovereignAccount } from "@/shared/lib/active-account";
import { YIELD_ON_COST } from "@/shared/lib/dividend-metrics";
import { cn } from "@/shared/lib/utils";
import {
  CALL_PRICE_METRIC,
  CLOSE_NOW_METRIC,
  DIVIDENDS_PAID_METRIC,
  MARGIN_INTEREST_METRIC,
  OWN_SHARE_METRIC,
  PRICE_RESULT_METRIC,
  SHORT_RENTAL_METRIC,
} from "@/shared/lib/leverage-metrics";
import {
  displayIsoDate,
  displayMoney,
  displayPercent,
  displayQuantity,
  displaySignedMoney,
} from "@/shared/lib/utils/display";
import type { Position } from "@/types";
import { useCorporateEvents } from "../hooks/queries/useCorporateEvents";
import { closeNowText } from "../lib/leverage-text";
import { positionEmptyText, positionTitle } from "../lib/position-account";

/** A posição da conta ativa (a do jogador ou a da gestora) no ativo, com o que está preso em ordens abertas. */
export function PositionCard({
  ticker,
  position,
  onClose,
}: {
  ticker: string;
  position: Position | null;
  /** Prepara a boleta com a ordem que encerra a operação alavancada */
  onClose: () => void;
}) {
  const held = position && Number(position.size) !== 0 ? position : null;
  const leverage = held?.leverage ?? null;
  const positive = held ? Number(held.return_value) >= 0 : true;
  const { data: events } = useCorporateEvents(ticker);
  const { fund } = useActiveAccount();

  return (
    <Card>
      <CardHeader>
        <CardTitle>{fund ? positionTitle(fund) : "Sua posição"}</CardTitle>
        {fund && (
          <Badge variant={isSovereignAccount(fund) ? "government" : "fund"} size="tag" className="justify-self-start">
            conta: {fund.name}
          </Badge>
        )}
      </CardHeader>
      <CardContent>
        {!held ? (
          <p className="text-[13px] text-muted-foreground">
            {fund ? positionEmptyText(fund, ticker) : `Você não tem ${ticker}.`}
          </p>
        ) : (
          <dl>
            {leverage && (
              <Badge variant={leverage.side === "short" ? "warning" : "info"} className="mb-1 justify-self-start">
                {leverage.side === "short" ? "vendida a descoberto" : "comprada com margem"}
              </Badge>
            )}
            <PositionRow label="Quantidade">
              {displayQuantity(held.size)}
              {Number(held.reserved) > 0 && (
                <span className="font-sans text-xs font-normal text-muted-foreground">
                  {" "}
                  · {displayQuantity(held.reserved)} em ordens
                </span>
              )}
            </PositionRow>
            <PositionRow label="Resultado" className={positive ? "text-success" : "text-destructive"}>
              {positive ? "+" : ""}
              {displayMoney(held.return_value)}{" "}
              <span className="text-xs">
                {positive ? "▲" : "▼"} {displayPercent(Math.abs(Number(held.return_pct)))}
              </span>
            </PositionRow>
            {/* Proventos da posição: o resultado acima é só preço */}
            {events && (
              <div className="-mx-(--card-spacing) mt-2 bg-warning-soft px-(--card-spacing) py-1">
                <PositionRow
                  label={
                    <span className="inline-flex items-center gap-1.5">
                      Proventos recebidos
                      <span className="size-2.5 rounded-[3px] bg-dividend-bar" aria-hidden="true" />
                    </span>
                  }
                >
                  {displayMoney(events.received_total)}
                </PositionRow>
                <PositionRow label={<MetricLabel metric={YIELD_ON_COST} />} last>
                  {events.yield_on_cost === null ? "—" : displayPercent(events.yield_on_cost, 1)}
                  {events.dividend_yield_12m !== null && (
                    <span className="font-sans text-xs font-normal text-faint-foreground">
                      {" "}
                      DY {displayPercent(events.dividend_yield_12m, 1)}
                    </span>
                  )}
                </PositionRow>
              </div>
            )}
            <PositionRow
              label={
                <span className="inline-flex items-center gap-1">
                  {leverage?.side === "short" ? "Preço médio de venda" : "Preço médio"}
                  <InfoHint label="O que é o preço médio" topic="average-price">
                    O total pago dividido pela quantidade. O lucro da venda é medido sobre ele, não sobre a última
                    compra.
                  </InfoHint>
                </span>
              }
            >
              {displayMoney(held.avg_price)}
            </PositionRow>
            <PositionRow label="Valor hoje" last={leverage === null}>
              {displayMoney(held.current_value)}
            </PositionRow>
            {leverage && <LeverageRows leverage={leverage} byFund={fund !== null} onClose={onClose} />}
          </dl>
        )}
      </CardContent>
    </Card>
  );
}

/** A operação alavancada da posição: garantia, empréstimo, o resultado em partes, a chamada de margem e o encerramento. */
function LeverageRows({
  leverage,
  byFund,
  onClose,
}: {
  leverage: NonNullable<Position["leverage"]>;
  byFund: boolean;
  onClose: () => void;
}) {
  const short = leverage.side === "short";
  const priceResult = Number(leverage.price_result);
  return (
    <>
      {Number(leverage.collateral) > 0 && (
        <PositionRow label="Garantia em caixa">{displayMoney(leverage.collateral)}</PositionRow>
      )}
      {Number(leverage.fi_block) > 0 && (
        <PositionRow label="Renda fixa bloqueada">{displayMoney(leverage.fi_block)}</PositionRow>
      )}
      {Number(leverage.loan) > 0 && <PositionRow label="Empréstimo">{displayMoney(leverage.loan)}</PositionRow>}
      <PositionRow
        label={<MetricLabel metric={PRICE_RESULT_METRIC} />}
        className={priceResult >= 0 ? "text-success" : "text-destructive"}
      >
        {priceResult > 0 ? "+" : ""}
        {displaySignedMoney(priceResult)}
      </PositionRow>
      {short && Number(leverage.dividends_paid) > 0 && (
        <PositionRow label={<MetricLabel metric={DIVIDENDS_PAID_METRIC} />}>
          {displayMoney(leverage.dividends_paid)}
        </PositionRow>
      )}
      <PositionRow label={<MetricLabel metric={short ? SHORT_RENTAL_METRIC : MARGIN_INTEREST_METRIC} />}>
        {displayMoney(leverage.charges_paid)}
      </PositionRow>
      <PositionRow
        label={<MetricLabel metric={OWN_SHARE_METRIC} />}
        className={cn(leverage.called && "text-destructive")}
      >
        {displayPercent(leverage.share, 0)}
      </PositionRow>
      {leverage.call_price !== null && (
        <PositionRow
          label={
            <span className="inline-flex items-center gap-1">
              Chamada de margem {short ? "acima de" : "abaixo de"}
              <MetricHint metric={CALL_PRICE_METRIC} />
            </span>
          }
          last
        >
          {displayMoney(leverage.call_price)}
        </PositionRow>
      )}
      {leverage.called && leverage.deadline && (
        <Alert variant="destructive" className="mt-3">
          <AlertTitle>Chamada de margem</AlertTitle>
          <AlertDescription>
            Se a {byFund ? "parte da gestora" : "sua parte"} não voltar acima de 30% até a abertura de{" "}
            {displayIsoDate(leverage.deadline)}, o jogo fecha a operação inteira. Até lá você pode reduzir ou encerrar a
            posição.
          </AlertDescription>
        </Alert>
      )}
      {/* Encerramento */}
      <div className="mt-3 grid gap-2">
        <p className="inline-flex items-center gap-1 text-[13px]">
          {closeNowText(leverage)}
          <MetricHint metric={CLOSE_NOW_METRIC} />
        </p>
        <Button type="button" variant="outline" size="sm" onClick={onClose}>
          Encerrar posição
        </Button>
      </div>
    </>
  );
}

/** Uma linha rótulo/valor da lista, com divisória embaixo (menos na última). */
function PositionRow({
  label,
  children,
  className,
  last = false,
}: {
  label: ReactNode;
  children: ReactNode;
  className?: string;
  last?: boolean;
}) {
  return (
    <div className={cn("flex items-center justify-between py-2 text-[13px]", !last && "border-b border-muted")}>
      <dt className="text-muted-foreground">{label}</dt>
      <dd className={cn("font-mono font-semibold", className)}>{children}</dd>
    </div>
  );
}
