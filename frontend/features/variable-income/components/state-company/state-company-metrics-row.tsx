import { Kpi } from "@/shared/components/kpi";
import { MetricLabel } from "@/shared/components/metric-hint";
import { Card, CardContent } from "@/shared/components/ui/card";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMonthName, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import type { StateCompanyDetail } from "@/types";
import { dividendYield, fairValueGap } from "../../lib/state-company";
import { STATE_BETA, STATE_DIVIDENDS, STATE_FAIR_VALUE } from "../../lib/state-company-metrics";

/** Quanto a estatal pagou nos 12 últimos meses, e quanto isso rende sobre o preço. */
export function DividendsKpi({ company }: { company: StateCompanyDetail }) {
  const yieldOnPrice = dividendYield(company);
  // Sem mês de lucro fechado, o primeiro dividendo sai sobre o mês seguinte ao da fundação
  const note =
    company.dividends === null
      ? company.founded_on && `o primeiro sai sobre o lucro de ${displayMonthName(company.founded_on, 1)}`
      : yieldOnPrice !== null && `${displayPercent(yieldOnPrice, 1)} do preço`;

  return (
    <Kpi
      label={<MetricLabel metric={STATE_DIVIDENDS} />}
      value={company.dividends === null ? "—" : displayMoney(company.dividends)}
      note={note}
    />
  );
}

/** Onde o preço está em relação ao valor justo. */
function fairValueNote(company: StateCompanyDetail) {
  const gap = fairValueGap(company);
  if (gap === null) return STATE_FAIR_VALUE.description;
  return (
    <>
      a ação está{" "}
      <b className="font-semibold text-foreground">
        {displayPercent(Math.abs(gap), 1)} {gap < 0 ? "abaixo" : "acima"}
      </b>{" "}
      dele
    </>
  );
}

/** Os números da estatal fundada: valor justo, dividendos e beta; a vendida deixa de ter valor justo. */
export function StateCompanyMetricsRow({ company }: { company: StateCompanyDetail }) {
  return (
    <Card>
      <CardContent>
        <div className={cn("grid gap-x-6 gap-y-5", company.fair_value === null ? "sm:grid-cols-2" : "sm:grid-cols-3")}>
          {/* Valor justo */}
          {company.fair_value !== null && (
            <Kpi
              label={<MetricLabel metric={STATE_FAIR_VALUE} />}
              value={displayMoney(company.fair_value)}
              note={fairValueNote(company)}
            />
          )}

          {/* Dividendos */}
          <DividendsKpi company={company} />

          {/* Beta */}
          {company.beta !== null && (
            <Kpi
              label={<MetricLabel metric={STATE_BETA} />}
              value={displayNumber(company.beta, 1)}
              note={`a bolsa cai 2%, ela cai ${displayNumber(Number(company.beta) * 2, 1)}%`}
            />
          )}
        </div>
      </CardContent>
    </Card>
  );
}
