import type { ReactNode } from "react";
import { MetricHint } from "@/shared/components/metric-hint";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { CALL_PRICE_METRIC } from "@/shared/lib/leverage-metrics";
import { displayMoney, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import type { LeveragePreview, OrderPreview, OrderType } from "@/types";
import { hasLimit } from "@/shared/lib/order-kind";

type OrderSummaryProps = {
  preview: OrderPreview;
  selling: boolean;
  kind: OrderType;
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
};

/** Resumo da ordem: a venda mostra só o total e o lucro; a compra, o preço, o total e o caixa. */
export function OrderSummary({
  preview,
  selling,
  kind,
  byAmount,
  overCash,
  quantityNumber,
  ticker,
  cashLabel,
  showFundShare,
  leverage,
}: OrderSummaryProps) {
  const shareAfter = `${displayPercent(preview.networth_share_after, 1)} do patrimônio`;
  // Na compra por valor a quantidade é estimada: o resumo marca com ≈ enquanto houver o que estimar
  const approx = Number(preview.quantity) > 0 ? "≈ " : "";

  return (
    <dl className="grid gap-1.5 border-t border-muted pt-3 text-[13px]">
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
              hasLimit(kind)
                ? "Preço limite"
                : kind === "stop"
                  ? "Teto da compra · o gatilho"
                  : "Preço estimado · melhor venda no book"
            }
            value={preview.price ? displayMoney(preview.price) : "—"}
          />
          {byAmount && (
            <Row label="Quantidade estimada" value={overCash ? "—" : `${approx}${displayQuantity(preview.quantity)}`} />
          )}
          <Row
            label="Total estimado"
            value={overCash ? "—" : `${byAmount ? approx : ""}${displayMoney(preview.total)}`}
            strong
          />
          <Row label={`${cashLabel} agora`} value={displayMoney(preview.cash_before)} />
          <Row
            label={`${cashLabel} depois`}
            value={overCash ? "—" : `${byAmount ? approx : ""}${displayMoney(preview.cash_after)}`}
          />
          {showFundShare && (
            <Row
              label={`${ticker} na gestora depois`}
              value={overCash ? "—" : `${byAmount ? approx : ""}${shareAfter}`}
            />
          )}
        </>
      )}
      {leverage && <LeverageRows leverage={leverage} />}
    </dl>
  );
}

/** O que a operação alavancada pede: a garantia, o empréstimo, o custo de um mês e o preço da chamada de margem. */
function LeverageRows({ leverage }: { leverage: LeveragePreview }) {
  const short = leverage.side === "short";
  return (
    <>
      <Row label={short ? "Garantia em caixa" : "Sua parte em caixa"} value={displayMoney(leverage.own_cash)} />
      {Number(leverage.own_fi) > 0 && (
        <Row label="Renda fixa de liquidez diária bloqueada" value={displayMoney(leverage.own_fi)} />
      )}
      {Number(leverage.loan) > 0 && <Row label="Empréstimo" value={displayMoney(leverage.loan)} />}
      <Row label={short ? "Aluguel de um mês" : "Juros de um mês"} value={displayMoney(leverage.monthly_cost)} />
      {leverage.call_price !== null && (
        <Row
          label={
            <span className="inline-flex items-center gap-1">
              Chamada de margem {short ? "acima de" : "abaixo de"}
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
export function SummarySkeleton({ rows }: { rows: number }) {
  return (
    <div className="grid gap-2.5 border-t border-muted pt-3">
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
