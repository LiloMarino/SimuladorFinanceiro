import { useState } from "react";
import { CardState } from "@/shared/components/card-state";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { Kpi } from "@/shared/components/kpi";
import { MarkedSlider } from "@/shared/components/marked-slider";
import { MetricHint, MetricLabel } from "@/shared/components/metric-hint";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import {
  Table,
  TableBody,
  TableCell,
  TableEmptyRow,
  TableHead,
  TableHeader,
  TableRow,
} from "@/shared/components/ui/table";
import { BASEL } from "@/shared/lib/bank-metrics";
import { displayMoney, displayMonthSlashYear, displayResult } from "@/shared/lib/utils/display";
import type { BankPanel } from "@/types";
import { useChangeBankPlan } from "../../hooks/mutations/useChangeBankPlan";
import { useBankMonths } from "../../hooks/queries/useBankMonths";
import { PAYOUT, ROE } from "../../lib/bank-metrics";
import { monthLines, netMonthProfit } from "../../lib/bank-month";
import { SaveBar } from "../save-bar";

const PAYOUT_MARKS = [0, 25, 50, 75, 100].map((value) => ({ value, label: `${value}%` }));

type ResultTabProps = {
  panel: BankPanel;
  /** Por que o dono não decide agora; nulo quando decide */
  frozenReason: string | null;
};

/** O lucro do mês até agora, linha a linha. */
function MonthCard({ panel }: { panel: BankPanel }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Este mês até agora</CardTitle>
      </CardHeader>
      <CardContent>
        {monthLines(panel).map((line) => (
          <KeyValueRow key={line.label} label={line.label} value={displayResult(line.value)} />
        ))}
        <KeyValueRow label="Lucro do mês até agora" value={displayResult(netMonthProfit(panel))} total />
      </CardContent>
    </Card>
  );
}

/** Quanto do lucro sai para os sócios no fim do mês. */
function PayoutCard({ panel, frozenReason }: ResultTabProps) {
  // Sem edição, a barra segue o plano que chega do servidor; a edição fica até salvar
  const [edit, setEdit] = useState<number | null>(null);
  const points = edit ?? Math.round(Number(panel.plan.payout) * 100);
  const change = useChangeBankPlan(panel.id, "payout");
  const profit = netMonthProfit(panel);

  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <span className="flex items-center gap-1">
            {PAYOUT.label}
            <MetricHint metric={PAYOUT} />
          </span>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid gap-4">
          <span className="font-mono text-[22px] font-semibold">{points}%</span>
          <MarkedSlider
            aria-label="Parte do lucro retirada"
            value={points}
            onValueChange={setEdit}
            min={0}
            max={100}
            step={1}
            marks={PAYOUT_MARKS}
            disabled={frozenReason !== null}
          />
          <p className="text-[13px] text-muted-foreground">
            {profit > 0
              ? `Com o lucro de agora (${displayMoney(profit)}), sairiam ${displayMoney((profit * points) / 100)} e ficariam ${displayMoney(profit - (profit * points) / 100)} no banco.`
              : "Sem lucro no mês até agora, não há o que retirar."}
          </p>
          <SaveBar
            label="Salvar retirada"
            reason={frozenReason}
            pending={change.isPending}
            onSave={() => change.mutate({ payout: (points / 100).toFixed(4) }, { onSuccess: () => setEdit(null) })}
          />
        </div>
      </CardContent>
    </Card>
  );
}

export function ResultTab({ panel, frozenReason }: ResultTabProps) {
  const { data: history, error, refetch } = useBankMonths(panel.id);
  const months = history ? [...history.months].reverse() : [];
  const count = history?.roe_months ?? 0;

  return (
    <div className="grid gap-5 pt-3">
      <div className="grid items-start gap-5 xl:grid-cols-3">
        <MonthCard panel={panel} />
        <PayoutCard panel={panel} frozenReason={frozenReason} />
        {/* Retorno sobre o patrimônio */}
        <Card>
          <CardContent>
            <Kpi
              label={<MetricLabel metric={ROE} />}
              value={!history || history.roe === null ? "—" : ROE.format(history.roe)}
              note={
                count === 0
                  ? "sem mês fechado"
                  : `lucro sobre o patrimônio médio, em ${count === 1 ? "1 mês fechado" : `${count} meses fechados`}`
              }
            />
          </CardContent>
        </Card>
      </div>

      {/* Meses fechados */}
      <Card>
        <CardHeader>
          <CardTitle>Meses fechados</CardTitle>
        </CardHeader>
        <CardContent>
          {!history ? (
            <CardState
              bare
              label="Carregando os meses"
              error={error}
              onRetry={() => void refetch()}
              errorTitle="Não deu para carregar os meses"
            >
              <Skeleton className="h-32" />
            </CardState>
          ) : (
            <Table density="compact">
              <TableHeader>
                <TableRow>
                  <TableHead>Mês</TableHead>
                  <TableHead numeric>Juro recebido</TableHead>
                  <TableHead numeric>Juro pago</TableHead>
                  <TableHead numeric>Perdas</TableHead>
                  <TableHead numeric>Imposto</TableHead>
                  <TableHead numeric>Lucro</TableHead>
                  <TableHead numeric>Retirado</TableHead>
                  <TableHead numeric>Patrimônio</TableHead>
                  <TableHead numeric>{BASEL.label}</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {months.length === 0 && <TableEmptyRow colSpan={9}>Nenhum mês fechado ainda.</TableEmptyRow>}
                {months.map((month) => (
                  <TableRow key={month.month}>
                    <TableCell>{displayMonthSlashYear(month.month)}</TableCell>
                    <TableCell numeric>{displayMoney(month.interest_income)}</TableCell>
                    <TableCell numeric>
                      {displayMoney(Number(month.deposit_interest) + Number(month.securities_interest))}
                    </TableCell>
                    <TableCell numeric>{displayMoney(month.losses)}</TableCell>
                    <TableCell numeric>{displayMoney(month.tax)}</TableCell>
                    <TableCell numeric tone={Number(month.profit) < 0 ? "destructive" : undefined}>
                      {displayResult(month.profit)}
                    </TableCell>
                    <TableCell numeric>{displayMoney(month.payout)}</TableCell>
                    <TableCell numeric>{displayMoney(month.equity)}</TableCell>
                    <TableCell numeric>{month.basel === null ? "—" : BASEL.format(month.basel)}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
