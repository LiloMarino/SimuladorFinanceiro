import { useState } from "react";
import { Kpi } from "@/shared/components/kpi";
import { MonthlySplitBars } from "@/shared/components/monthly-split-bars";
import { RecentPicker } from "@/shared/components/recent-picker";
import { Button } from "@/shared/components/ui/button";
import { Card, CardAction, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyTitle } from "@/shared/components/ui/empty";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { displayMoney, displayMonthName, displayMonthYear } from "@/shared/lib/utils/display";
import type { StateCompanyDetail, StateCompanyYear } from "@/types";
import { useStateCompanyYear } from "../../hooks/queries/useStateCompanyYear";
import { openMonthNote, policyBands, reasonText, yearComparison } from "../../lib/state-company";

const toNumber = (value: string | null) => (value === null ? null : Number(value));

/** Os totais do ano, a comparação e as doze barras. */
function YearResult({ data, company, today }: { data: StateCompanyYear; company: StateCompanyDetail; today: string }) {
  return (
    <div className="grid gap-4">
      {/* Totais */}
      <div className="flex flex-wrap items-end gap-x-8 gap-y-3">
        <Kpi
          label={`Lucro por ação em ${data.year}`}
          value={displayMoney(data.totals.profit)}
          tone={Number(data.totals.profit) < 0 ? "destructive" : "default"}
        />
        <Kpi label={`Dividendo por ação em ${data.year}`} value={displayMoney(data.totals.dividend)} />
        <p className="pb-0.5 text-[13px] text-muted-foreground">{yearComparison(data, company, today)}</p>
      </div>

      {/* Mês a mês */}
      <MonthlySplitBars
        year={data.year}
        values={data.months.map((month) => ({
          month: month.month,
          total: toNumber(month.profit),
          part: toNumber(month.dividend),
          note: reasonText(month),
        }))}
        labels={{ total: "Lucro", part: "Dividendo", rest: "Resto do lucro", loss: "Prejuízo" }}
        band={{ label: "Política", spans: policyBands(data.months) }}
        footnote={openMonthNote(data, company.status, today)}
      />
    </div>
  );
}

/** O lucro e o dividendo da estatal, um ano por vez; o seletor abre no ano do último mês fechado. */
export function StateCompanyYearCard({ company, today }: { company: StateCompanyDetail; today: string }) {
  const [picked, setPicked] = useState<number | null>(null);
  const latest = useStateCompanyYear(company.ticker, null);
  const shown = useStateCompanyYear(company.ticker, picked);

  // Nenhum mês fechou: a vendida fica sem o cartão, e a recém-fundada diz quando sai o primeiro
  if (latest.data === null) {
    if (company.privatized_on !== null || company.founded_on === null) return null;
    return (
      <Card>
        <CardHeader>
          <CardTitle>Lucro e dividendo por mês</CardTitle>
        </CardHeader>
        <CardContent>
          <Empty variant="dashed">
            <EmptyHeader>
              <EmptyTitle>A estatal foi fundada em {displayMonthYear(company.founded_on)}</EmptyTitle>
              <EmptyDescription>
                O primeiro lucro fecha no fim de {displayMonthName(company.founded_on, 1)}, e o primeiro dividendo sai
                sobre ele.
              </EmptyDescription>
            </EmptyHeader>
          </Empty>
        </CardContent>
      </Card>
    );
  }

  const years = (latest.data ?? shown.data)?.years ?? [];
  const year = picked ?? latest.data?.year;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Lucro e dividendo por mês</CardTitle>
        {year !== undefined && years.length > 0 && (
          <CardAction>
            <RecentPicker
              items={years.map((item) => ({
                value: String(item),
                label: String(item),
                cell: <span className="font-mono font-semibold">{item}</span>,
              }))}
              value={String(year)}
              // O ano mais recente volta a acompanhar o último mês fechado
              onChange={(value) => setPicked(Number(value) === latest.data?.year ? null : Number(value))}
              aria-label="Ano do resultado"
              title={`Anos da estatal · ${years.length}`}
              noun="anos"
              description="O lucro e o dividendo de um ano por vez."
            />
          </CardAction>
        )}
      </CardHeader>
      <CardContent>
        {shown.data ? (
          <YearResult data={shown.data} company={company} today={today} />
        ) : shown.error ? (
          <Empty variant="dashed">
            <EmptyHeader>
              <EmptyTitle>Não deu para carregar {year ?? "os resultados"}</EmptyTitle>
              <EmptyDescription>
                O servidor não respondeu.{years.length > 1 && " Os outros anos continuam disponíveis."}
              </EmptyDescription>
            </EmptyHeader>
            <EmptyContent>
              <Button variant="outline" size="sm" onClick={() => void shown.refetch()}>
                Tentar de novo
              </Button>
            </EmptyContent>
          </Empty>
        ) : (
          <Skeleton className="h-99" />
        )}
      </CardContent>
    </Card>
  );
}
