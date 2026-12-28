import { CardState } from "@/shared/components/card-state";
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
import { displayMoney, displayMonthSlashYear, displayNumber, displayResult } from "@/shared/lib/utils/display";
import { useCompanyMonths } from "../hooks/queries/useCompanyMonths";
import { SALES_LIMIT_SHORT } from "../lib/company-labels";
import { MARKET_SHARE } from "../lib/company-metrics";

/** Os meses fechados da empresa, do mais novo ao mais antigo. */
export function ClosedMonthsCard({ companyId }: { companyId: number }) {
  const { data: history, error, refetch } = useCompanyMonths(companyId);
  const months = history ? [...history.months].reverse() : [];

  return (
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
                  <TableCell numeric>{displayResult(month.cash_change)}</TableCell>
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
  );
}
