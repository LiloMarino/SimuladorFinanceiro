import { useState } from "react";
import { CardState } from "@/shared/components/card-state";
import { FundSection } from "@/shared/components/fund-section";
import { InfoHint } from "@/shared/components/info-hint";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { Kpi } from "@/shared/components/kpi";
import { MetricHint } from "@/shared/components/metric-hint";
import { MonthlySplitBars } from "@/shared/components/monthly-split-bars";
import { RecentPicker } from "@/shared/components/recent-picker";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { useSimulationState } from "@/shared/hooks/queries/useSimulationState";
import { BASEL } from "@/shared/lib/bank-metrics";
import { capitalize } from "@/shared/lib/utils";
import {
  displayMoney,
  displayMoneyCompact,
  displayMonthName,
  displayMonthYear,
  displayPercent,
  displayResult,
} from "@/shared/lib/utils/display";
import type { BankHistory, BankPanel } from "@/types";
import { useBankMonths } from "../../hooks/queries/useBankMonths";
import {
  closedYears,
  lateSeries,
  profitBars,
  windowed,
  worstLate,
  yearSummary,
  type HistoryWindow,
} from "../../lib/bank-history";
import { monthLines, netMonthProfit } from "../../lib/bank-month";
import { HistoryLines } from "../history-lines";
import { PayoutCard } from "../payout-card";
import { WindowToggle } from "../window-toggle";

const PROFIT_LABELS = {
  total: "Lucro",
  part: "Pago",
  rest: "Ficou no banco",
  loss: "Prejuízo",
  partLegend: "Virou dividendo",
  extra: "Calote",
};

type Months = BankHistory["months"];

/** O lucro mês a mês, um ano por vez, com a parte paga em dividendos e o calote. */
function ProfitCard({ months, today }: { months: Months; today: string | undefined }) {
  const [picked, setPicked] = useState<number | null>(null);
  const years = closedYears(months);
  const latest = years.at(-1);
  const year = picked ?? latest;

  if (year === undefined) {
    return (
      <FundSection title="Lucro do mês">
        <div className="grid gap-1 py-6 text-center">
          <b className="font-semibold">Nenhum mês fechado ainda</b>
          <p className="text-[13px] text-muted-foreground">O primeiro lucro sai na virada do mês.</p>
        </div>
      </FundSection>
    );
  }

  const summary = yearSummary(months, year);
  const ongoing = today !== undefined && Number(today.slice(0, 4)) === year;

  return (
    <FundSection
      title="Lucro do mês"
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
          onChange={(value) => setPicked(Number(value) === latest ? null : Number(value))}
          title={`Anos do banco · ${years.length}`}
          noun="anos"
          description="O lucro de um ano por vez."
        />
      }
    >
      <div className="grid gap-4">
        <div className="flex flex-wrap items-end gap-x-8 gap-y-2">
          <Kpi
            label={`Lucro em ${year}`}
            value={displayResult(summary.profit)}
            tone={summary.profit < 0 ? "destructive" : "default"}
          />
          <Kpi label={`Dividendos em ${year}`} value={displayMoney(summary.payout)} />
          <p className="pb-0.5 text-[13px] text-muted-foreground">
            {ongoing ? `Ano em andamento: ${summary.closed} de 12 meses fechados.` : "Ano fechado."}
          </p>
        </div>
        <MonthlySplitBars
          thousands
          year={year}
          values={profitBars(months)}
          labels={PROFIT_LABELS}
          footnote={
            ongoing && today
              ? `Em R$ mil. ${capitalize(displayMonthName(today))} fecha no último pregão do mês.`
              : "Em R$ mil."
          }
        />
      </div>
    </FundSection>
  );
}

/** O título com a dica ao lado. */
const hinted = (title: string, children: React.ReactNode) => (
  <span className="flex items-center gap-1">
    {title}
    <InfoHint label={`O que é ${title.toLocaleLowerCase("pt-BR")}`}>{children}</InfoHint>
  </span>
);

/** Atraso, Basileia e o quanto do captado está emprestado, mês a mês. */
function HistoryCards({ panel, months }: { panel: BankPanel; months: Months }) {
  const [range, setRange] = useState<HistoryWindow>("year");
  const late = lateSeries(months);
  const worst = worstLate(late);
  const shown = windowed(months, range);

  const credit = Number(panel.credit);
  const overdue = Number(panel.credit_overdue);
  const captured =
    Object.values(panel.public_deposits).reduce((total, value) => total + Number(value), 0) + Number(panel.securities);

  return (
    <>
      {/* Período dos três gráficos */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-base font-semibold">Mês a mês</h2>
        <WindowToggle value={range} onChange={setRange} />
      </div>

      <FundSection
        title={hinted(
          "Crédito em atraso",
          <p>
            Quanto do dinheiro emprestado está com parcela vencida. 2% quer dizer que, de cada R$ 100 emprestados, R$ 2
            estão atrasados. Nos bancos grandes do Brasil fica entre 2% e 6%; acima disso o calote começa a comer o
            lucro.
          </p>,
        )}
      >
        <div className="grid gap-3">
          <p className="text-[13px] text-muted-foreground">
            {credit <= 0
              ? "O banco ainda não emprestou."
              : `${displayPercent(overdue / credit, 1)} do crédito está atrasado: ${displayMoney(overdue)} de ${displayMoney(credit)}.`}
            {worst && ` O pior mês foi ${displayMonthYear(worst.month)}, com ${displayPercent(worst.late, 1)}.`}
          </p>
          {late.length > 0 && (
            <HistoryLines
              data={windowed(late, range)}
              lines={[{ key: "late", label: "Atrasado", color: "var(--destructive)", swatch: "border-destructive" }]}
              format={(value) => displayPercent(value, 1)}
              // Atraso pequeno pede mais uma casa para os valores do eixo se distinguirem
              tick={(value) => displayPercent(value, worst && worst.late < 0.01 ? 2 : 1)}
            />
          )}
        </div>
      </FundSection>

      <FundSection
        title={
          <span className="flex items-center gap-1">
            {BASEL.label}
            <MetricHint metric={BASEL} />
          </span>
        }
      >
        <div className="grid gap-3">
          <p className="text-[13px] text-muted-foreground">{baselSentence(panel)}</p>
          {shown.length > 0 && (
            <HistoryLines
              data={shown.map((month) => ({
                month: month.month,
                basel: month.basel === null ? null : Number(month.basel),
              }))}
              lines={[
                { key: "basel", label: BASEL.label, color: "var(--expansion-bank)", swatch: "border-expansion-bank" },
              ]}
              format={(value) => displayPercent(value, 1)}
              tick={(value) => displayPercent(value, 0)}
              marks={[
                {
                  value: Number(panel.minimum_basel),
                  label: `Mínimo ${displayPercent(panel.minimum_basel, 1)}`,
                  color: "var(--destructive)",
                  swatch: "border-destructive",
                },
                {
                  value: Number(panel.plan.target_basel),
                  label: `Alvo ${displayPercent(panel.plan.target_basel, 1)}`,
                  color: "var(--success)",
                  swatch: "border-success",
                },
              ]}
              bands={[
                { from: 0, to: Number(panel.critical_basel), color: "var(--destructive)" },
                { from: Number(panel.critical_basel), to: Number(panel.minimum_basel), color: "var(--chart-3)" },
              ]}
            />
          )}
        </div>
      </FundSection>

      <FundSection
        title={hinted(
          "Emprestado e captado",
          <p>Quando o emprestado chega perto do captado, sobra pouco caixa para os saques.</p>,
        )}
      >
        <div className="grid gap-3">
          <p className="text-[13px] text-muted-foreground">
            {captured <= 0 ? "O banco ainda não captou nada." : lentSentence(Math.round((credit / captured) * 100))}
          </p>
          {shown.length > 0 && (
            <HistoryLines
              data={shown.map((month) => ({
                month: month.month,
                captured: Number(month.deposits) + Number(month.securities),
                lent: Number(month.credit),
              }))}
              lines={[
                { key: "captured", label: "Captado", color: "var(--chart-1)", swatch: "border-chart-1" },
                { key: "lent", label: "Emprestado", color: "var(--expansion-bank)", swatch: "border-expansion-bank" },
              ]}
              format={(value) => displayMoney(value)}
              tick={(value) => displayMoneyCompact(value)}
            />
          )}
        </div>
      </FundSection>
    </>
  );
}

/** Quanto está emprestado para cada R$ 100 captados; acima disso, o banco empresta também o dinheiro dos donos. */
function lentSentence(lent: number): string {
  const text = `R$ ${lent.toLocaleString("pt-BR")} estão emprestados`;
  return lent > 100
    ? `Para cada R$ 100 captados, ${text}: o que passa de R$ 100 é dinheiro dos donos.`
    : `De cada R$ 100 captados, ${text}.`;
}

/** A Basileia de hoje em uma frase. */
function baselSentence({ basel, minimum_basel: minimum, plan }: BankPanel): string {
  const target = displayPercent(plan.target_basel, 1);
  if (basel === null) return `O banco ainda não emprestou. Ele empresta até chegar ao alvo de ${target}.`;
  const now = displayPercent(basel, 1);
  if (Number(basel) < Number(minimum)) return `${now}, abaixo do mínimo. O banco parou de emprestar.`;
  if (Number(basel) > Number(plan.target_basel)) {
    return `${now}, com folga. O banco empresta até chegar ao alvo de ${target}.`;
  }
  return `${now}, no alvo de ${target}. O banco só empresta de novo quando houver folga.`;
}

/** O lucro do mês até agora, linha a linha. */
function MonthCard({ panel }: { panel: BankPanel }) {
  return (
    <FundSection title="Este mês até agora">
      {monthLines(panel).map((line) => (
        <KeyValueRow key={line.label} label={line.label} value={displayResult(line.value)} />
      ))}
      <KeyValueRow label="Lucro até agora" value={displayResult(netMonthProfit(panel))} total />
    </FundSection>
  );
}

type ResultTabProps = {
  panel: BankPanel;
  /** Por que o dono não decide agora; nulo quando decide */
  frozenReason: string | null;
};

export function ResultTab({ panel, frozenReason }: ResultTabProps) {
  const { data: history, error, refetch } = useBankMonths(panel.id);
  const { data: simulation } = useSimulationState();
  const today = simulation?.current_date ?? undefined;

  return (
    <div className="grid items-start gap-5 pt-3 xl:grid-cols-[minmax(0,1fr)_300px] 2xl:grid-cols-[minmax(0,1fr)_340px]">
      <div className="grid min-w-0 gap-5">
        {history ? (
          <>
            <ProfitCard months={history.months} today={today} />
            <HistoryCards panel={panel} months={history.months} />
          </>
        ) : (
          <CardState
            bare
            label="Carregando os meses"
            error={error}
            onRetry={() => void refetch()}
            errorTitle="Não deu para carregar os meses"
          >
            <Skeleton className="h-80" />
            <Skeleton className="h-60" />
          </CardState>
        )}
      </div>

      <div className="grid gap-5">
        <MonthCard panel={panel} />
        <PayoutCard panel={panel} months={history?.months ?? []} frozenReason={frozenReason} />
      </div>
    </div>
  );
}
