import type { ReactNode } from "react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Badge } from "@/shared/components/ui/badge";
import { MetricLabel } from "@/shared/components/metric-hint";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { isSovereignAccount } from "@/shared/lib/active-account";
import { YIELD_ON_COST } from "@/shared/lib/dividend-metrics";
import { cn } from "@/shared/lib/utils";
import { OWN_SHARE_METRIC } from "@/shared/lib/leverage-metrics";
import { displayIsoDate, displayMoney, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import type { Position } from "@/types";
import { useCorporateEvents } from "../hooks/queries/useCorporateEvents";
import { positionEmptyText, positionTitle } from "../lib/position-account";

/** A posição da conta ativa (a do jogador ou a da gestora) no ativo, com o que está preso em ordens abertas. */
export function PositionCard({ ticker, position }: { ticker: string; position: Position | null }) {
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
            <PositionRow label={leverage?.side === "short" ? "Preço médio de venda" : "Preço médio"}>
              {displayMoney(held.avg_price)}
            </PositionRow>
            <PositionRow label="Valor hoje" last={leverage === null}>
              {displayMoney(held.current_value)}
            </PositionRow>
            {leverage && <LeverageRows leverage={leverage} />}
          </dl>
        )}
      </CardContent>
    </Card>
  );
}

/** A operação alavancada da posição: garantia, empréstimo, custo pago, sua parte e a chamada de margem. */
function LeverageRows({ leverage }: { leverage: NonNullable<Position["leverage"]> }) {
  const short = leverage.side === "short";
  return (
    <>
      {Number(leverage.collateral) > 0 && (
        <PositionRow label="Garantia em caixa">{displayMoney(leverage.collateral)}</PositionRow>
      )}
      {Number(leverage.fi_block) > 0 && (
        <PositionRow label="Renda fixa bloqueada">{displayMoney(leverage.fi_block)}</PositionRow>
      )}
      {Number(leverage.loan) > 0 && <PositionRow label="Empréstimo">{displayMoney(leverage.loan)}</PositionRow>}
      <PositionRow label={short ? "Aluguel pago" : "Juros pagos"}>{displayMoney(leverage.charges_paid)}</PositionRow>
      <PositionRow
        label={<MetricLabel metric={OWN_SHARE_METRIC} />}
        className={cn(leverage.called && "text-destructive")}
        last={!leverage.called}
      >
        {displayPercent(leverage.share, 0)}
      </PositionRow>
      {leverage.called && leverage.deadline && (
        <Alert variant="destructive" className="mt-3">
          <AlertTitle>Chamada de margem</AlertTitle>
          <AlertDescription>
            Deixe {displayMoney(leverage.restore)} em caixa livre ou em renda fixa de liquidez diária até{" "}
            {displayIsoDate(leverage.deadline)}, ou o jogo fecha parte da operação com prejuízo.
          </AlertDescription>
        </Alert>
      )}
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
