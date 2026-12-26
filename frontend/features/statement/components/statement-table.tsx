import { Badge } from "@/shared/components/ui/badge";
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
import { displayMoney, displayNumericDayMonth, displayQuantity, displaySignedMoney } from "@/shared/lib/utils/display";
import type { StatementRow } from "@/types";
import { dayLabel, groupByDay } from "../lib/statement-days";
import {
  isForcedCut,
  noCashNote,
  STATEMENT_GROUP_LABELS,
  statementDescription,
  typeGroup,
} from "../lib/statement-types";

const COLUMNS = 6;

type StatementTableProps = {
  rows: StatementRow[];
  /** A primeira página ainda não chegou */
  pending: boolean;
  /** Há filtro escolhido: o vazio fala do filtro */
  filtering: boolean;
};

function Amount({ row }: { row: StatementRow }) {
  const delta = Number(row.delta);
  if (delta === 0) return <span className="text-muted-foreground">{displayMoney(row.amount)}</span>;
  return delta > 0 ? (
    <span className="text-success">+ {displayMoney(row.amount)}</span>
  ) : (
    <span className="text-destructive">− {displayMoney(row.amount)}</span>
  );
}

/** O ativo da linha; na opção e no contrato futuro, o código dele, com a ação da opção embaixo. */
function AssetName({ row }: { row: StatementRow }) {
  const name = row.derivative_code ?? row.ticker;
  if (name === null) return <span className="text-muted-foreground">—</span>;
  return (
    <>
      <span className="font-semibold">{name}</span>
      {row.derivative_code !== null && row.ticker !== null && (
        <span className="block text-xs text-muted-foreground">de {row.ticker}</span>
      )}
    </>
  );
}

function StatementLine({ row }: { row: StatementRow }) {
  const note = noCashNote(row);
  return (
    <TableRow>
      <TableCell numeric>{displayNumericDayMonth(row.date)}</TableCell>
      <TableCell wrap>
        <span className="flex flex-wrap items-center gap-2">
          {statementDescription(row, displayQuantity)}
          {isForcedCut(row.event_type) && <Badge variant="destructive">corte forçado</Badge>}
        </span>
        {note && <span className="block text-xs text-muted-foreground">{note}</span>}
      </TableCell>
      <TableCell>
        <AssetName row={row} />
      </TableCell>
      <TableCell>
        <Badge variant="secondary">{STATEMENT_GROUP_LABELS[typeGroup(row.event_type)]}</Badge>
      </TableCell>
      <TableCell numeric>
        <Amount row={row} />
      </TableCell>
      <TableCell numeric>
        <span className={Number(row.balance_after) < 0 ? "text-destructive" : undefined}>
          {displaySignedMoney(row.balance_after)}
        </span>
      </TableCell>
    </TableRow>
  );
}

/** Os lançamentos, com uma faixa de data antes de cada pregão. */
export function StatementTable({ rows, pending, filtering }: StatementTableProps) {
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead numeric>Data</TableHead>
          <TableHead>Lançamento</TableHead>
          <TableHead>Ativo</TableHead>
          <TableHead>Tipo</TableHead>
          <TableHead numeric>Valor</TableHead>
          <TableHead numeric>Saldo depois</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {pending &&
          Array.from({ length: 6 }, (_, i) => (
            <TableRow key={i}>
              {Array.from({ length: COLUMNS }, (_, j) => (
                <TableCell key={j}>
                  <Skeleton className="h-3.5 w-full max-w-28" />
                </TableCell>
              ))}
            </TableRow>
          ))}
        {!pending && rows.length === 0 && (
          <TableEmptyRow colSpan={COLUMNS}>
            <p className="text-sm text-muted-foreground">
              {filtering
                ? "Nenhum lançamento passa pelos filtros. Afrouxe um deles para ver mais."
                : "Nenhum dinheiro entrou nem saiu do caixa ainda."}
            </p>
          </TableEmptyRow>
        )}
        {groupByDay(rows).map((day) => (
          <DayRows key={day.date} date={day.date} rows={day.rows} />
        ))}
      </TableBody>
    </Table>
  );
}

function DayRows({ date, rows }: { date: string; rows: StatementRow[] }) {
  return (
    <>
      <TableRow variant="group">
        <TableCell variant="group" colSpan={COLUMNS}>
          {dayLabel(date)}
        </TableCell>
      </TableRow>
      {rows.map((row) => (
        <StatementLine key={row.id} row={row} />
      ))}
    </>
  );
}
