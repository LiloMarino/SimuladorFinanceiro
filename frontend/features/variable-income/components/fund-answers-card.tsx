import type { ReactNode } from "react";
import { Link } from "react-router-dom";
import { ChevronRight, RefreshCw, TriangleAlert } from "lucide-react";
import { FundReturnChart } from "@/shared/components/fund-return-chart";
import { HoldingDonut } from "@/shared/components/holding-donut";
import { MetricHint } from "@/shared/components/metric-hint";
import { RecentSplitBars } from "@/shared/components/monthly-split-bars";
import { NoResultYet } from "@/shared/components/no-result-yet";
import { SeriesLegend, type SeriesLegendItem } from "@/shared/components/series-legend";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardTitle } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { useFundReturns } from "@/shared/hooks/queries/useFundReturns";
import { FUND_BAR_LABELS, fundMonthBars } from "@/shared/lib/fund-month-bars";
import { FUND_FEES, PROFIT_PER_QUOTA, TOTAL_RETURN } from "@/shared/lib/fund-metrics";
import type { MetricInfo } from "@/shared/lib/metric-info";
import { premium } from "@/shared/lib/fund-quota";
import { cdiGap, fundStage, netWorthOf } from "@/shared/lib/fund-view";
import { compositionOf } from "@/shared/lib/holding-classes";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayMonthName, displayPercent } from "@/shared/lib/utils/display";
import type { FundDetails, FundReturns } from "@/types";

/** Uma das quatro perguntas do quadro. */
function Question({ title, metric, children }: { title: string; metric?: MetricInfo; children: ReactNode }) {
  return (
    <section className="grid min-w-0 content-start gap-3">
      <CardTitle>
        <span className="flex items-center gap-1.5">
          {title}
          {metric && <MetricHint metric={metric} />}
        </span>
      </CardTitle>
      {children}
    </section>
  );
}

/** O começo da frase de lucro: em quantos dos meses fechados a gestora lucrou. */
function profitSentence(returns: FundReturns) {
  const total = returns.months.length;
  const profitable = returns.profitable_months;
  if (total === 1) return profitable === 1 ? "Lucro no único mês fechado." : "Prejuízo no único mês fechado.";
  return `Lucro em ${profitable} dos ${total} ${total < 12 ? "meses fechados" : "últimos meses"}.`;
}

/** Quantos meses deram lucro, o que foi pago por cota e as barras deles. */
function ProfitAnswer({ returns, price }: { returns: FundReturns; price: number }) {
  return (
    <>
      <p className="text-[13px]">
        <b>{profitSentence(returns)}</b> Pagou <b className="font-mono">{displayMoney(returns.paid_per_quota)}</b> por
        cota{price > 0 && `, ${displayPercent(Number(returns.paid_per_quota) / price, 1)} do preço`}.
      </p>
      <RecentSplitBars values={fundMonthBars(returns.months)} labels={FUND_BAR_LABELS} />
    </>
  );
}

/** O retorno do período curto contra o CDI, em uma frase e nas duas linhas. */
function CdiAnswer({ period, young }: { period: NonNullable<FundReturns["twelve_months"]>; young: boolean }) {
  const gap = cdiGap(period);

  return (
    <>
      <p className="text-[13px]">
        <b>{gap.above ? "Sim." : "Não."}</b> Rendeu {displayPercent(period.fund_return, 1)}{" "}
        {young ? "desde a abertura" : "em 12 meses"},{" "}
        <b className={cn(gap.above ? "text-success" : "text-destructive")}>{gap.text}</b>.
      </p>
      <FundReturnChart points={period.points} height={110} />
    </>
  );
}

/** As duas taxas, o que levaram de cada cota e o preço contra o patrimônio. */
function CostAnswer({ fund }: { fund: FundDetails }) {
  const stage = fundStage(fund);
  const nav = fund.nav === null ? null : Number(fund.nav);
  const price = fund.price === null ? null : Number(fund.price);
  const gap = stage === "listed" && nav !== null && price !== null ? premium(price, nav) : null;

  return (
    <>
      <p className="text-[13px]">
        {displayPercent(fund.management_fee, 1, { trim: true })} do patrimônio por ano, mais{" "}
        {displayPercent(fund.performance_fee, 1, { trim: true })} do que render acima do CDI.
        {fund.last_report !== null && (
          <>
            {" "}
            Em 12 meses foram <b className="font-mono">{displayMoney(fund.fees.received_12m_per_quota)}</b> por cota, já
            descontados do lucro.
          </>
        )}
      </p>
      {stage === "offer" && fund.offer_price !== null ? (
        <p className="text-[13px]">Na oferta, a cota sai pelo patrimônio: {displayMoney(fund.offer_price)}.</p>
      ) : (
        nav !== null && (
          <p className="text-[13px]">
            A cota tem <b className="font-mono">{displayMoney(nav)}</b> de patrimônio, e o preço{" "}
            {gap === null
              ? "abre com a oferta"
              : `está ${displayPercent(Math.abs(gap), 1)} ${gap < 0 ? "abaixo" : "acima"} do patrimônio`}
            .
          </p>
        )
      )}
    </>
  );
}

/** As cores das barras e das linhas do quadro, mais o caminho para o mês a mês. */
function AnswersFooter({ fundId, returns }: { fundId: number; returns: FundReturns }) {
  const items: SeriesLegendItem[] = [
    { label: FUND_BAR_LABELS.partLegend, swatch: "bg-chart-1" },
    { label: FUND_BAR_LABELS.rest, swatch: "bg-risk-base" },
    ...(returns.months.some((month) => Number(month.profit) < 0)
      ? [{ label: FUND_BAR_LABELS.loss, swatch: "bg-destructive" }]
      : []),
    { label: "Gestora", swatch: "border-fund", line: "solid" },
    { label: "CDI", swatch: "border-chart-9", line: "dashed" },
  ];

  return (
    <div className="flex flex-wrap items-center justify-between gap-3">
      <SeriesLegend items={items} />
      <Button variant="link" size="sm" nativeButton={false} render={<Link to={`/funds/${fundId}?tab=result`} />}>
        Mês a mês na gestora
        <ChevronRight />
      </Button>
    </div>
  );
}

/** O quadro da compra da cota: dá lucro, ganha do CDI, onde o dinheiro está e quanto custa. */
export function FundAnswersCard({ fund }: { fund: FundDetails }) {
  const { data: returns, error, refetch } = useFundReturns(fund);
  const report = fund.last_report;
  const price = Number(fund.price ?? fund.nav ?? 0);

  /** A resposta que depende dos meses fechados, com o esqueleto e o erro dela. */
  const answer = (subject: string, content: (loaded: FundReturns) => ReactNode) => {
    if (returns) return content(returns);
    if (!error) return <Skeleton className="h-44" aria-label={`Carregando ${subject}`} />;
    return (
      <Alert variant="destructive">
        <TriangleAlert />
        <AlertTitle>Não deu para carregar {subject}</AlertTitle>
        <AlertDescription>
          O servidor não respondeu. O resto da página continua valendo.
          <Button size="sm" variant="outline" className="mt-2" onClick={() => void refetch()}>
            <RefreshCw />
            Tentar de novo
          </Button>
        </AlertDescription>
      </Alert>
    );
  };

  return (
    <Card>
      <CardContent>
        <div className="grid gap-4">
          <div className="grid gap-x-8 gap-y-6 md:grid-cols-2">
            <Question title="Dá lucro?" metric={PROFIT_PER_QUOTA}>
              {report === null ? (
                <NoResultYet fund={fund} />
              ) : (
                answer("o lucro", (loaded) => <ProfitAnswer returns={loaded} price={price} />)
              )}
            </Question>
            <Question title="Ganha do CDI?" metric={TOTAL_RETURN}>
              {report === null ? (
                <p className="text-[13px] text-muted-foreground">A comparação começa com o primeiro mês fechado.</p>
              ) : (
                answer(
                  "o retorno",
                  (loaded) =>
                    loaded.twelve_months && (
                      <CdiAnswer period={loaded.twelve_months} young={loaded.months.length < 12} />
                    ),
                )
              )}
            </Question>
            <Question title="Onde o dinheiro está?">
              <HoldingDonut composition={report ? compositionOf(report.positions) : fund.composition} size={96} />
              {report === null ? (
                <p className="text-xs text-muted-foreground">Patrimônio de {displayMoneyWhole(netWorthOf(fund))}.</p>
              ) : (
                returns?.net_worth != null && (
                  <p className="text-xs text-muted-foreground">
                    Patrimônio de {displayMoneyWhole(returns.net_worth)}, no fim de {displayMonthName(report.day)}.
                  </p>
                )
              )}
            </Question>
            <Question title="Quanto custa?" metric={FUND_FEES}>
              <CostAnswer fund={fund} />
            </Question>
          </div>
          {report !== null && returns && <AnswersFooter fundId={fund.id} returns={returns} />}
        </div>
      </CardContent>
    </Card>
  );
}
