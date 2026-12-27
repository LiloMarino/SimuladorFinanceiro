import { CardState } from "@/shared/components/card-state";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { Badge } from "@/shared/components/ui/badge";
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
import {
  displayMoney,
  displayMonthNameYear,
  displayMonthSlashYear,
  displayNumber,
  displayResult,
  displaySignedMoney,
} from "@/shared/lib/utils/display";
import type { CompanyMonth, CompanyPanel } from "@/types";
import { useCompanyMonths } from "../../hooks/queries/useCompanyMonths";
import { SALES_LIMIT_SHORT } from "../../lib/company-labels";
import { MARKET_SHARE } from "../../lib/company-metrics";
import { monthLines, profitCashGap } from "../../lib/company-month";

/** A conta de um mês fechado, da receita ao lucro. */
function MonthStatement({ month }: { month: CompanyMonth }) {
  const gap = profitCashGap(month);

  return (
    <Card>
      <CardHeader>
        <CardTitle>A conta de {displayMonthNameYear(month.month)}</CardTitle>
      </CardHeader>
      <CardContent>
        {monthLines(month).map((line) => (
          <KeyValueRow key={line.label} label={line.label} value={displayResult(line.value)} />
        ))}
        <KeyValueRow label="Lucro do mês" value={displayResult(month.profit)} total />
        <div className="mt-3">
          <KeyValueRow label="O caixa mudou" value={displaySignedMoney(month.cash_change)} />
          {gap && <p className="pt-1 text-xs text-muted-foreground">{gap}</p>}
        </div>
      </CardContent>
    </Card>
  );
}

/** Produção e venda do mês: o que saiu da fábrica, o que foi vendido e o custo de cada unidade. */
function MonthUnits({ month }: { month: CompanyMonth }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Produção e venda</CardTitle>
      </CardHeader>
      <CardContent>
        <KeyValueRow label="Produzido" value={`${displayNumber(month.produced, 0)} un.`} />
        <KeyValueRow label="Vendido" value={`${displayNumber(month.sold, 0)} un.`} />
        <KeyValueRow label="No estoque no fim do mês" value={`${displayNumber(month.stock_units, 0)} un.`} />
        <KeyValueRow label="Preço de venda" value={displayMoney(month.price)} />
        <KeyValueRow label="Material de uma unidade" value={displayMoney(month.material_cost_per_unit)} />
        <KeyValueRow label={MARKET_SHARE.label} value={MARKET_SHARE.format(month.market_share)} />
        <KeyValueRow
          label="O que segurou a venda"
          value={
            <Badge variant="secondary" size="sm">
              {SALES_LIMIT_SHORT[month.limit]}
            </Badge>
          }
          valueClassName=""
        />
      </CardContent>
    </Card>
  );
}

export function ResultTab({ panel }: { panel: CompanyPanel }) {
  const { data: history, error, refetch } = useCompanyMonths(panel.company_id);
  const months = history ? [...history.months].reverse() : [];
  const last = panel.last_month;

  return (
    <div className="grid gap-5 pt-3">
      {last === null ? (
        <Card>
          <CardContent>
            <p className="text-[13px] text-muted-foreground">
              A empresa ainda não fechou um mês. Na virada, a conta dele aparece aqui, linha a linha, da receita ao
              lucro.
            </p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid items-start gap-5 xl:grid-cols-2">
          <MonthStatement month={last} />
          <MonthUnits month={last} />
        </div>
      )}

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
                  <TableHead numeric>Produzido</TableHead>
                  <TableHead numeric>Vendido</TableHead>
                  <TableHead numeric>Preço</TableHead>
                  <TableHead numeric>Receita</TableHead>
                  <TableHead numeric>Lucro</TableHead>
                  <TableHead numeric>Caixa</TableHead>
                  <TableHead numeric>Patrimônio</TableHead>
                  <TableHead numeric>Fatia</TableHead>
                  <TableHead>Segurou a venda</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {months.length === 0 && <TableEmptyRow colSpan={10}>Nenhum mês fechado ainda.</TableEmptyRow>}
                {months.map((month) => (
                  <TableRow key={month.month}>
                    <TableCell>{displayMonthSlashYear(month.month)}</TableCell>
                    <TableCell numeric>{displayNumber(month.produced, 0)}</TableCell>
                    <TableCell numeric>{displayNumber(month.sold, 0)}</TableCell>
                    <TableCell numeric>{displayMoney(month.price)}</TableCell>
                    <TableCell numeric>{displayMoney(month.revenue)}</TableCell>
                    <TableCell numeric tone={Number(month.profit) < 0 ? "destructive" : undefined}>
                      {displayResult(month.profit)}
                    </TableCell>
                    <TableCell numeric>{displaySignedMoney(month.cash_change)}</TableCell>
                    <TableCell numeric>{displayMoney(month.equity)}</TableCell>
                    <TableCell numeric>{MARKET_SHARE.format(month.market_share)}</TableCell>
                    <TableCell>{SALES_LIMIT_SHORT[month.limit]}</TableCell>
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
