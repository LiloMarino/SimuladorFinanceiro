import { MetricHint } from "@/shared/components/metric-hint";
import { QuantityStepper } from "@/shared/components/quantity-stepper";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { StackedBar } from "@/shared/components/stacked-bar";
import { gradeTone } from "@/shared/lib/credit";
import { displayMoneyCompact, displayPercent } from "@/shared/lib/utils/display";
import type { BankPanel } from "@/types";
import { GRADES, percentOf, roomFor } from "../lib/bank-credit";
import { LINE_LABEL } from "../lib/bank-labels";
import { EXPECTED_DEFAULT, LOAN_MARGIN } from "../lib/bank-metrics";
import type { Split } from "../lib/bank-split";

const BAR_TONE = { success: "bg-success", warning: "bg-warning", destructive: "bg-destructive" } as const;

const percent = (value: number) => displayPercent(value, 1);

type CreditTableProps = {
  cells: BankPanel["cells"];
  /** A linha de crédito cujo juro e calote a tabela mostra */
  line: BankPanel["cells"][number]["line"];
  grades: Split;
  /** O juro do banco sobre o de mercado, em pontos */
  adjustment: number;
  /** A procura ao juro do banco em relação à de mercado */
  demand: number;
  disabled: boolean;
  onChange: (grades: Split) => void;
};

/** Cada nota de quem pede: quanto do dinheiro novo vai para ela, o que rende, o que perde e o que já tem. */
export function CreditTable({ cells, line, grades, adjustment, demand, disabled, onChange }: CreditTableProps) {
  return (
    <Table density="dense" aria-label={`Notas de crédito, linha ${LINE_LABEL[line]}`}>
      <TableHeader>
        <TableRow>
          <TableHead>Nota</TableHead>
          <TableHead>Parte do dinheiro novo</TableHead>
          <TableHead>
            <span className="sr-only">Atalho</span>
          </TableHead>
          <TableHead numeric>Juro ao ano</TableHead>
          <TableHead numeric>
            <span className="inline-flex items-center gap-1">
              Calote
              <MetricHint metric={EXPECTED_DEFAULT} />
            </span>
          </TableHead>
          <TableHead numeric>
            <span className="inline-flex items-center gap-1">
              Sobra
              <MetricHint metric={LOAN_MARGIN} />
            </span>
          </TableHead>
          <TableHead numeric>Emprestado</TableHead>
          <TableHead numeric>Ainda cabe</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {GRADES.map((grade) => {
          const cell = cells.find((item) => item.grade === grade && item.line === line);
          if (!cell) return null;
          const share = percentOf(grades[grade]);
          const rate = Number(cell.rate) + adjustment / 100;
          const tone = gradeTone(grade);
          const muted = share === 0 ? "muted" : undefined;

          return (
            <TableRow key={grade}>
              <TableCell>
                <Badge variant={tone} size="tag">
                  {grade}
                </Badge>
              </TableCell>
              <TableCell>
                <div className="flex items-center gap-3">
                  <QuantityStepper
                    size="sm"
                    name={`a parte da nota ${grade}`}
                    value={share}
                    step={5}
                    min={0}
                    max={100}
                    label={`${share.toLocaleString("pt-BR")}%`}
                    disabled={disabled}
                    onChange={(next) => onChange({ ...grades, [grade]: String(next) })}
                  />
                  <StackedBar
                    className="hidden w-18 2xl:flex"
                    segments={[{ key: grade, fraction: Math.min(share, 100) / 100, color: BAR_TONE[tone] }]}
                  />
                </div>
              </TableCell>
              <TableCell>
                <Button
                  variant="link"
                  size="sm"
                  disabled={disabled}
                  aria-label={`Emprestar só para a nota ${grade}`}
                  onClick={() => onChange({ [grade]: "100" })}
                >
                  Só ela
                </Button>
              </TableCell>
              <TableCell numeric tone={muted}>
                {percent(rate)}
              </TableCell>
              <TableCell numeric tone={muted}>
                {percent(Number(cell.default_rate))}
              </TableCell>
              <TableCell numeric tone={muted}>
                <b className="font-semibold">{percent(rate - Number(cell.default_rate))}</b>
              </TableCell>
              <TableCell numeric tone={muted}>
                {displayMoneyCompact(Number(cell.current) + Number(cell.overdue))}
              </TableCell>
              <TableCell numeric tone={muted}>
                {displayMoneyCompact(roomFor(cell, demand))}
              </TableCell>
            </TableRow>
          );
        })}
      </TableBody>
    </Table>
  );
}
