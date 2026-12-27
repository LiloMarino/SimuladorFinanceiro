import { Fragment } from "react";
import { MetricLabel } from "@/shared/components/metric-hint";
import { InfoHint } from "@/shared/components/info-hint";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { BankPanel } from "@/types";
import { LINE_LABEL } from "../lib/bank-labels";
import { EXPECTED_DEFAULT, LOAN_MARGIN } from "../lib/bank-metrics";

/** Cada linha e nota: o juro cobrado contra o calote esperado, o que está emprestado e o que ainda cabe. */
export function CreditTable({ panel }: { panel: BankPanel }) {
  const grades = Object.keys(panel.plan.grades);

  return (
    <Card>
      <CardHeader>
        <CardTitle>Cada linha e nota hoje</CardTitle>
      </CardHeader>
      <CardContent>
        <Table density="compact">
          <TableHeader>
            <TableRow>
              <TableHead>Nota</TableHead>
              <TableHead numeric>Juro cobrado ao ano</TableHead>
              <TableHead numeric>
                <MetricLabel metric={EXPECTED_DEFAULT} />
              </TableHead>
              <TableHead numeric>
                <MetricLabel metric={LOAN_MARGIN} />
              </TableHead>
              <TableHead numeric>Emprestado em dia</TableHead>
              <TableHead numeric>Em atraso</TableHead>
              <TableHead numeric>
                <span className="inline-flex items-center gap-1">
                  Ainda cabe no público
                  <InfoHint label="O que é o que ainda cabe no público">
                    <p>Quanto o público ainda quer tomar nesta linha e nota, somando todos os bancos da sala.</p>
                  </InfoHint>
                </span>
              </TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {Object.keys(panel.plan.lines).map((line) => (
              <Fragment key={line}>
                <TableRow variant="group">
                  <TableCell variant="group" colSpan={7}>
                    {LINE_LABEL[line as keyof typeof LINE_LABEL]}
                  </TableCell>
                </TableRow>
                {grades.map((grade) => {
                  const cell = panel.cells.find((item) => item.line === line && item.grade === grade);
                  if (!cell) return null;
                  const margin = Number(cell.rate) - Number(cell.default_rate);
                  return (
                    <TableRow key={grade}>
                      <TableCell>{grade}</TableCell>
                      <TableCell numeric>{displayPercent(cell.rate, 1)}</TableCell>
                      <TableCell numeric>{EXPECTED_DEFAULT.format(cell.default_rate)}</TableCell>
                      <TableCell numeric tone={margin < 0 ? "destructive" : undefined}>
                        {LOAN_MARGIN.format(margin)}
                      </TableCell>
                      <TableCell numeric>{displayMoney(cell.current)}</TableCell>
                      <TableCell numeric tone={Number(cell.overdue) > 0 ? "warning" : undefined}>
                        {displayMoney(cell.overdue)}
                      </TableCell>
                      <TableCell numeric>{displayMoney(cell.market_room)}</TableCell>
                    </TableRow>
                  );
                })}
              </Fragment>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  );
}
