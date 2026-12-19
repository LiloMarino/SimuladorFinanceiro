import type { ReactNode } from "react";
import { Ruler } from "lucide-react";
import { MetricHint } from "@/shared/components/metric-hint";
import { PlayerAvatar } from "@/shared/components/player-avatar";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { displayMoney, displayNumber, displaySignedPercent } from "@/shared/lib/utils/display";
import type { MonteCarloRun, MonteCarloSummary } from "@/types";
import { displayWins, marginOfError } from "../lib/futures";
import { FUTURES_MEDIAN_RATIO, FUTURES_OUTCOMES, FUTURES_WINS } from "../lib/futures-metrics";

type RunTableProps = {
  summary: MonteCarloRun["summary"];
  futureCount: MonteCarloRun["future_count"];
};

/** O consolidado de `futureCount` futuros: uma linha por participante e, por último, o 100% CDI como régua. */
export function RunTable({ summary, futureCount }: RunTableProps) {
  const margin = marginOfError(futureCount);

  return (
    <Table>
      <TableHeader>
        <TableRow variant="head-group">
          <TableHead top rowSpan={2}>
            Estratégia
          </TableHead>
          <TableHead numeric wrap top rowSpan={2}>
            <HeadLabel label={FUTURES_WINS.label} description={FUTURES_WINS.description}>
              <MetricHint
                metric={FUTURES_WINS}
                extra={
                  <p>
                    Com {futureCount} futuros, esse percentual pode errar até ±{margin} pontos só pela sorte dos futuros
                    sorteados.
                  </p>
                }
              />
            </HeadLabel>
          </TableHead>
          <TableHead numeric wrap top rowSpan={2}>
            <HeadLabel label={FUTURES_MEDIAN_RATIO.label} description={FUTURES_MEDIAN_RATIO.description}>
              <MetricHint metric={FUTURES_MEDIAN_RATIO} />
            </HeadLabel>
          </TableHead>
          <TableHead numeric wrap top colSpan={3}>
            <HeadLabel label={FUTURES_OUTCOMES.label} description={FUTURES_OUTCOMES.description}>
              <MetricHint metric={FUTURES_OUTCOMES} />
            </HeadLabel>
          </TableHead>
        </TableRow>
        <TableRow>
          <TableHead numeric>Pior futuro</TableHead>
          <TableHead numeric>Futuro do meio</TableHead>
          <TableHead numeric>Melhor futuro</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {summary.map((row) => (
          <SummaryRow key={row.nickname} row={row} />
        ))}
      </TableBody>
    </Table>
  );
}

type HeadLabelProps = { label: string; description: string; children: ReactNode };

/** O rótulo da coluna, a dica ao lado e a descrição curta embaixo. */
function HeadLabel({ label, description, children }: HeadLabelProps) {
  return (
    <span className="grid justify-items-end gap-0.5">
      <span className="inline-flex items-center gap-1">
        {label}
        {children}
      </span>
      <span className="max-w-48 text-xs font-normal text-muted-foreground">{description}</span>
    </span>
  );
}

function SummaryRow({ row }: { row: MonteCarloSummary }) {
  return (
    <TableRow variant={row.is_reference ? "subtle" : "default"}>
      <TableCell>
        <span className="flex items-center gap-2.5">
          {row.is_reference ? (
            <span className="grid size-7 shrink-0 place-items-center rounded-full bg-secondary text-muted-foreground">
              <Ruler className="size-3.5" />
            </span>
          ) : (
            <PlayerAvatar nickname={row.nickname} color={row.color} bot size="sm" />
          )}
          <span className="grid min-w-0">
            <span className="max-w-56 truncate font-semibold" title={row.nickname}>
              {row.is_reference ? "100% CDI (régua)" : row.nickname}
            </span>
            {row.is_reference && <span className="text-xs text-muted-foreground">Tudo no CDI, em cada futuro</span>}
          </span>
        </span>
      </TableCell>
      <TableCell numeric>
        {row.wins === null ? <span className="text-muted-foreground">—</span> : displayWins(row.wins, row.futures)}
      </TableCell>
      <TableCell numeric>
        {row.median_ratio === null ? (
          <span className="text-muted-foreground">—</span>
        ) : (
          displayNumber(row.median_ratio, 2)
        )}
      </TableCell>
      {[row.worst, row.median, row.best].map((outcome, index) => (
        <TableCell key={index} numeric>
          <span className="grid justify-items-end">
            <span>{displayMoney(outcome.net_worth)}</span>
            <span className="text-xs text-muted-foreground">
              {displaySignedPercent(outcome.return_on_contributed, 0)} sobre o aportado
            </span>
          </span>
        </TableCell>
      ))}
    </TableRow>
  );
}
