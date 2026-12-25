import { useState } from "react";
import { CardState } from "@/shared/components/card-state";
import { FundReturnChart } from "@/shared/components/fund-return-chart";
import { FundSection } from "@/shared/components/fund-section";
import { MetricHint } from "@/shared/components/metric-hint";
import { SeriesLegend } from "@/shared/components/series-legend";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { useFundReturns } from "@/shared/hooks/queries/useFundReturns";
import { TOTAL_RETURN } from "@/shared/lib/fund-metrics";
import { cdiGap } from "@/shared/lib/fund-view";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMonthYear, displayPercent } from "@/shared/lib/utils/display";
import type { FundDetails, FundReturns } from "@/types";

const PERIODS = [
  { value: "twelve_months", label: "12 meses" },
  { value: "since_listing", label: "Desde a abertura" },
] as const;

type Period = (typeof PERIODS)[number]["value"];

/** A conta de R$ 100 por extenso e as duas linhas dela. */
function PeriodResult({ period }: { period: NonNullable<FundReturns["twelve_months"]> }) {
  const first = period.points[0];
  const last = period.points.at(-1);
  if (!first || !last) return null;
  const gap = cdiGap(period);

  return (
    <div className="grid gap-3">
      <p className="text-[13px]">
        <b className="font-mono">{displayMoney(first.fund)}</b> aplicados em {displayMonthYear(first.day)} valem{" "}
        <b className="font-mono">{displayMoney(last.fund)}</b>, contando os rendimentos. No CDI valeriam{" "}
        <b className="font-mono">{displayMoney(last.cdi)}</b>. A gestora está{" "}
        <b className={cn(gap.above ? "text-success" : "text-destructive")}>{gap.text}</b>.
      </p>
      <FundReturnChart points={period.points} height={200} />
      <SeriesLegend
        items={[
          { label: `Gestora · ${displayPercent(period.fund_return, 1)}`, swatch: "border-fund", line: "solid" },
          { label: `CDI · ${displayPercent(period.cdi_return, 1)}`, swatch: "border-chart-9", line: "dashed" },
        ]}
      />
    </div>
  );
}

/** O retorno da gestora contra o CDI nos últimos 12 meses ou desde a abertura da oferta. */
export function FundReturnCard({ fund }: { fund: FundDetails }) {
  const [chosen, setChosen] = useState<Period>("twelve_months");
  const { data: returns, error, refetch } = useFundReturns(fund);
  const title = "Retorno contra o CDI";

  if (!returns) {
    return (
      <CardState
        title={title}
        label="Carregando o retorno"
        error={error}
        onRetry={() => void refetch()}
        errorTitle="Não deu para carregar o retorno"
        errorDescription="O servidor não respondeu. O resto da página continua valendo."
      >
        <Skeleton className="h-64" />
      </CardState>
    );
  }

  const period = returns[chosen];
  // Sem mês fechado não há o que comparar
  if (!period) return null;

  return (
    <FundSection
      title={
        <span className="flex items-center gap-1.5">
          {title}
          <MetricHint metric={TOTAL_RETURN} />
        </span>
      }
      action={
        <ToggleGroup
          variant="segmented"
          aria-label="Período do retorno"
          value={[chosen]}
          onValueChange={(values) => {
            const next = PERIODS.find((item) => item.value === values[0]);
            if (next) setChosen(next.value);
          }}
        >
          {PERIODS.map((item) => (
            <ToggleGroupItem key={item.value} value={item.value}>
              {item.label}
            </ToggleGroupItem>
          ))}
        </ToggleGroup>
      }
    >
      <PeriodResult period={period} />
    </FundSection>
  );
}
