import type { ReactNode } from "react";
import { InfoHint } from "@/shared/components/info-hint";
import { MetricHint } from "@/shared/components/metric-hint";
import { Card, CardContent } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { CALL_PRICE_METRIC } from "@/shared/lib/leverage-metrics";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import type { OrderExecution } from "@/shared/lib/order-kind";
import type { LeveragePreview, OrderPreview } from "@/types";

type OrderSummaryProps = {
  preview: OrderPreview;
  selling: boolean;
  execution: OrderExecution;
  /** A ordem espera um gatilho: o preço mostrado é o dele quando executa a mercado */
  triggered: boolean;
  byAmount: boolean;
  /** A compra por valor passa do caixa: o que dependeria da quantidade vira "—" */
  overCash: boolean;
  quantityNumber: number;
  ticker: string;
  cashLabel: string;
  /** Conta de gestora (não o Fundo Soberano) ativa: mostra a fatia da gestora no ativo */
  showFundShare: boolean;
  /** A operação alavancada que a ordem abre; nulo quando a ordem sai só do que o jogador tem */
  leverage: LeveragePreview | null;
  /** Resumo preso ao pé da boleta chapada: o rodapé já traz a divisória */
  flush?: boolean;
};

/** Resumo da ordem: a venda mostra só o total e o lucro; a compra, o preço, o total e o caixa. */
export function OrderSummary({
  preview,
  selling,
  execution,
  triggered,
  byAmount,
  overCash,
  quantityNumber,
  ticker,
  cashLabel,
  showFundShare,
  leverage,
  flush = false,
}: OrderSummaryProps) {
  const shareAfter = `${displayPercent(preview.networth_share_after, 1)} do patrimônio`;
  // Na compra por valor a quantidade é estimada: o resumo marca com ≈ enquanto houver o que estimar
  const approx = Number(preview.quantity) > 0 ? "≈ " : "";
  // Na compra com margem o caixa vira uma linha e o empréstimo ganha um quadro próprio
  const onMargin = leverage?.side === "margin";

  return (
    <>
      <dl className={cn("grid gap-1.5 text-[13px]", !flush && "border-t border-muted pt-3")}>
        {selling ? (
          <>
            <Row label="Total se executar" value={displayMoney(preview.total)} strong />
            {preview.profit !== null && (
              <Row
                label={`Lucro estimado · sobre preço médio ${displayMoney(averagePrice(preview, quantityNumber))}`}
                value={`${Number(preview.profit) >= 0 ? "+" : "-"}${displayMoney(Math.abs(Number(preview.profit)))}`}
                tone={Number(preview.profit) >= 0 ? "positive" : "negative"}
              />
            )}
            {showFundShare && <Row label={`${ticker} na gestora depois`} value={shareAfter} />}
          </>
        ) : (
          <>
            <Row
              label={
                execution === "limit" ? (
                  "Preço limite"
                ) : triggered ? (
                  "Teto da compra · o gatilho"
                ) : flush ? (
                  <span className="inline-flex items-center gap-1">
                    Preço estimado
                    <InfoHint label="Como o preço estimado é calculado" topic="order-types">
                      <span className="text-left text-xs leading-snug">
                        A ordem a mercado compra pelas melhores ofertas de venda do livro, uma a uma. O preço final pode
                        variar se o livro mudar antes de executar.
                      </span>
                    </InfoHint>
                  </span>
                ) : (
                  "Preço estimado · melhor venda no book"
                )
              }
              value={preview.price ? displayMoney(preview.price) : "—"}
            />
            {byAmount && (
              <Row
                label="Quantidade estimada"
                value={overCash ? "—" : `${approx}${displayQuantity(preview.quantity)}`}
              />
            )}
            <Row
              label="Total estimado"
              value={overCash ? "—" : `${byAmount ? approx : ""}${displayMoney(preview.total)}`}
              strong
            />
            {onMargin ? (
              <Row
                label={cashLabel}
                value={`${displayMoney(preview.cash_before)} → ${displayMoney(preview.cash_after)}`}
              />
            ) : (
              <>
                {!flush && <Row label={`${cashLabel} agora`} value={displayMoney(preview.cash_before)} />}
                <Row
                  label={`${cashLabel} depois`}
                  value={overCash ? "—" : `${byAmount ? approx : ""}${displayMoney(preview.cash_after)}`}
                />
              </>
            )}
            {showFundShare && (
              <Row
                label={`${ticker} na gestora depois`}
                value={overCash ? "—" : `${byAmount ? approx : ""}${shareAfter}`}
              />
            )}
          </>
        )}
        {leverage && !onMargin && <LeverageRows leverage={leverage} />}
      </dl>
      {leverage && onMargin && <MarginBox leverage={leverage} />}
    </>
  );
}

/** O quadro da compra com margem: o que a corretora empresta, o custo de um mês e o preço da chamada de margem. */
function MarginBox({ leverage }: { leverage: LeveragePreview }) {
  return (
    <Card variant="warning" size="sm">
      <CardContent>
        <div className="grid gap-1.5 text-[13px]">
          {Number(leverage.loan) > 0 && (
            <MarginRow
              label={
                <>
                  <b className="font-semibold text-warning">Margem</b> · a corretora empresta
                </>
              }
              value={displayMoney(leverage.loan)}
            />
          )}
          {Number(leverage.own_fi) > 0 && (
            <MarginRow label="Renda fixa de liquidez diária bloqueada" value={displayMoney(leverage.own_fi)} />
          )}
          <MarginRow label="Juros de um mês" value={displayMoney(leverage.monthly_cost)} />
          {leverage.call_price !== null && (
            <MarginRow
              label={
                <span className="inline-flex items-center gap-1">
                  Chamada de margem abaixo de
                  <MetricHint metric={CALL_PRICE_METRIC} />
                </span>
              }
              value={displayMoney(leverage.call_price)}
            />
          )}
        </div>
      </CardContent>
    </Card>
  );
}

function MarginRow({ label, value }: { label: ReactNode; value: string }) {
  return (
    <div className="flex justify-between gap-3">
      <span>{label}</span>
      <span className="font-mono font-semibold">{value}</span>
    </div>
  );
}

/** O que a venda a descoberto pede: a garantia, o aluguel de um mês e o preço da chamada de margem. */
function LeverageRows({ leverage }: { leverage: LeveragePreview }) {
  return (
    <>
      <Row label="Garantia em caixa" value={displayMoney(leverage.own_cash)} />
      {Number(leverage.own_fi) > 0 && (
        <Row label="Renda fixa de liquidez diária bloqueada" value={displayMoney(leverage.own_fi)} />
      )}
      {Number(leverage.loan) > 0 && <Row label="Empréstimo" value={displayMoney(leverage.loan)} />}
      <Row label="Aluguel de um mês" value={displayMoney(leverage.monthly_cost)} />
      {leverage.call_price !== null && (
        <Row
          label={
            <span className="inline-flex items-center gap-1">
              Chamada de margem acima de
              <MetricHint metric={CALL_PRICE_METRIC} />
            </span>
          }
          value={displayMoney(leverage.call_price)}
        />
      )}
    </>
  );
}

/** Linhas do resumo enquanto a prévia carrega. */
export function SummarySkeleton({ rows, flush = false }: { rows: number; flush?: boolean }) {
  return (
    <div className={cn("grid gap-2.5", !flush && "border-t border-muted pt-3")}>
      {Array.from({ length: rows }, (_, i) => (
        <div key={i} className="flex justify-between">
          <Skeleton className="h-3.5 w-[150px]" />
          <Skeleton className="h-3.5 w-20" />
        </div>
      ))}
    </div>
  );
}

/** Preço médio da posição: o preço da ordem menos o lucro por ação. */
function averagePrice(preview: OrderPreview, quantity: number) {
  return Number(preview.price) - Number(preview.profit) / quantity;
}

function Row({
  label,
  value,
  strong = false,
  tone,
}: {
  label: ReactNode;
  value: string;
  strong?: boolean;
  tone?: "positive" | "negative" | undefined;
}) {
  const color = tone === "positive" ? "text-success" : tone === "negative" ? "text-destructive" : "";
  return (
    <div className="flex justify-between gap-3">
      <dt className="text-muted-foreground">{label}</dt>
      <dd className={`font-mono ${strong ? "font-semibold" : ""} ${color}`}>{value}</dd>
    </div>
  );
}
