import { useState } from "react";
import { CardState } from "@/shared/components/card-state";
import { FundSection } from "@/shared/components/fund-section";
import { Kpi } from "@/shared/components/kpi";
import { MetricHint } from "@/shared/components/metric-hint";
import { MonthlySplitBars } from "@/shared/components/monthly-split-bars";
import { NoResultYet } from "@/shared/components/no-result-yet";
import { RecentPicker } from "@/shared/components/recent-picker";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { FUND_BAR_LABELS, fundMonthBars } from "@/shared/lib/fund-month-bars";
import { PROFIT_PER_QUOTA } from "@/shared/lib/fund-metrics";
import { capitalize } from "@/shared/lib/utils";
import { displayMoney, displayMonthName, displayMonthYear } from "@/shared/lib/utils/display";
import type { FundDetails, FundYear } from "@/types";
import { useFundYear } from "../hooks/queries/useFundYear";
import { rateBands } from "../lib/fund-rate-bands";

/** A frase ao lado dos totais: o primeiro ano, o ano em andamento ou o ano anterior. */
function yearNote(data: FundYear, fund: FundDetails, ongoing: boolean) {
  if (data.year === data.years[0] && fund.listed_on !== null) {
    return `Primeiro ano: a oferta pública foi em ${displayMonthYear(fund.listed_on)}.`;
  }
  if (ongoing) return `Ano em andamento: ${data.months.length} de 12 meses fechados.`;
  if (data.previous === null) return null;
  return `Em ${data.year - 1}: lucro de ${displayMoney(data.previous.profit_per_quota)} e rendimento de ${displayMoney(data.previous.paid_per_quota)}.`;
}

/** Os totais do ano e as doze barras. */
function YearResult({ data, fund }: { data: FundYear; fund: FundDetails }) {
  const { cum_date_on } = fund.distribution;
  const ongoing = data.year === Number(cum_date_on.slice(0, 4));

  return (
    <div className="grid gap-4">
      {/* Totais */}
      <div className="flex flex-wrap items-end gap-x-8 gap-y-3">
        <Kpi
          label={`Lucro em ${data.year}`}
          value={displayMoney(data.totals.profit_per_quota)}
          tone={Number(data.totals.profit_per_quota) < 0 ? "destructive" : "default"}
        />
        <Kpi label={`Rendimento pago em ${data.year}`} value={displayMoney(data.totals.paid_per_quota)} />
        <p className="pb-0.5 text-[13px] text-muted-foreground">{yearNote(data, fund, ongoing)}</p>
      </div>

      {/* Mês a mês */}
      <MonthlySplitBars
        year={data.year}
        values={fundMonthBars(data.months)}
        labels={FUND_BAR_LABELS}
        band={{ label: "Parte", spans: rateBands(data.months) }}
        footnote={ongoing ? `${capitalize(displayMonthName(cum_date_on))} fecha no último pregão do mês.` : undefined}
      />
    </div>
  );
}

/** O lucro e o rendimento por cota, um ano por vez; o seletor abre no ano do último mês fechado. */
export function FundProfitCard({ fund }: { fund: FundDetails }) {
  const [picked, setPicked] = useState<number | null>(null);
  const latest = useFundYear(fund, null);
  const shown = useFundYear(fund, picked);
  const title = (
    <span className="flex items-center gap-1.5">
      {PROFIT_PER_QUOTA.label}
      <MetricHint metric={PROFIT_PER_QUOTA} />
    </span>
  );

  if (latest.data === null) {
    return (
      <FundSection title={title}>
        <NoResultYet fund={fund} />
      </FundSection>
    );
  }

  const years = latest.data?.years ?? [];
  const year = picked ?? latest.data?.year;

  if (!shown.data) {
    return (
      <CardState
        title={year === undefined ? PROFIT_PER_QUOTA.label : `${PROFIT_PER_QUOTA.label} em ${year}`}
        label="Carregando o lucro"
        error={shown.error}
        onRetry={() => void shown.refetch()}
        errorTitle="Não deu para carregar o lucro"
        errorDescription="O servidor não respondeu. O resto da página continua valendo."
      >
        <Skeleton className="h-99" />
      </CardState>
    );
  }

  return (
    <FundSection
      title={title}
      action={
        <RecentPicker
          aria-label="Ano do resultado"
          items={years.map((item) => ({
            value: String(item),
            label: String(item),
            cell: <span className="font-mono font-semibold">{item}</span>,
          }))}
          value={String(year)}
          // O ano mais recente volta a acompanhar o último mês fechado
          onChange={(value) => setPicked(Number(value) === latest.data?.year ? null : Number(value))}
          title={`Anos da gestora · ${years.length}`}
          noun="anos"
          description="O lucro e o rendimento de um ano por vez."
        />
      }
    >
      <YearResult data={shown.data} fund={fund} />
    </FundSection>
  );
}
