import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { displayDayMonth, displayMoney, displayResult } from "@/shared/lib/utils/display";
import type { OptionPreview } from "@/types";
import { outcomeName } from "../../lib/option-payoff";
import { payoffReading, shownPayoff } from "../../lib/option-ticket-text";
import type { OptionGoal } from "../../lib/option-goals";
import { PayoffChart } from "./payoff-chart";

type Payoff = NonNullable<OptionPreview["payoff"]>;

type PayoffCardProps = {
  ticker: string;
  goal: OptionGoal;
  /** A prévia da ordem na tela; `undefined` enquanto a primeira é conferida */
  preview: OptionPreview | undefined;
};

/** Quanto a ordem ganha ou perde no vencimento: a frase de leitura, o gráfico e a conta de cada final. */
export function PayoffCard({ ticker, goal, preview }: PayoffCardProps) {
  // O preço da linha da tabela sob o cursor ou o foco, marcado no gráfico
  const [highlight, setHighlight] = useState<string | null>(null);

  if (!preview) return <Skeleton className="h-80" />;

  const { payoff, sharesOnly } = shownPayoff(goal, preview);
  const reading = payoffReading(goal, preview);

  return (
    <Card>
      <CardHeader>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <CardTitle>Quanto você ganha ou perde em {displayDayMonth(preview.order.expiry)}</CardTitle>
          {payoff && (
            <div className="flex flex-wrap items-center gap-3 text-xs text-muted-foreground">
              <span className="inline-flex items-center gap-1.5">
                <span aria-hidden className="h-0.5 w-4 bg-primary" />
                {sharesOnly ? `ações com a ${preview.order.action === "buy" ? "proteção" : "venda"}` : "seu resultado"}
              </span>
              {sharesOnly && (
                <span className="inline-flex items-center gap-1.5">
                  <span aria-hidden className="w-4 border-t-2 border-dashed border-faint-foreground" />
                  só as ações
                </span>
              )}
            </div>
          )}
        </div>
      </CardHeader>
      <CardContent>
        <div className="grid gap-3">
          {payoff ? (
            <>
              {reading && <p className="text-sm">{reading}</p>}
              <PayoffChart
                payoff={payoff}
                sharesOnly={sharesOnly}
                spot={preview.spot}
                strike={preview.order.strike}
                buying={preview.order.action === "buy"}
                highlight={highlight}
              />
              <OutcomeTable
                ticker={ticker}
                buying={preview.order.action === "buy"}
                withShares={sharesOnly !== null}
                outcomes={payoff.outcomes}
                onHighlight={setHighlight}
              />
            </>
          ) : (
            <p className="text-sm text-muted-foreground">
              Essa ordem fecha a posição que você tem: não sobra nada para esperar o vencimento.
            </p>
          )}
        </div>
      </CardContent>
    </Card>
  );
}

type OutcomeTableProps = {
  ticker: string;
  buying: boolean;
  withShares: boolean;
  outcomes: Payoff["outcomes"];
  onHighlight: (price: string | null) => void;
};

const toneOf = (value: string) => (Number(value) > 0 ? "success" : Number(value) < 0 ? "destructive" : undefined);

/** Um final por linha, com as parcelas que somam o resultado. */
function OutcomeTable({ ticker, buying, withShares, outcomes, onHighlight }: OutcomeTableProps) {
  return (
    <div className="overflow-hidden rounded-lg border border-border">
      <Table density="dense">
        <TableHeader>
          <TableRow>
            <TableHead wrap>Se {ticker} terminar em</TableHead>
            <TableHead numeric wrap>
              {buying ? "A opção paga" : "Você paga"}
            </TableHead>
            <TableHead numeric wrap>
              {buying ? "Você pagou" : "Você recebeu"}
            </TableHead>
            {withShares && (
              <TableHead numeric wrap>
                As ações
              </TableHead>
            )}
            <TableHead numeric>Resultado</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {outcomes.map((outcome) => (
            <TableRow
              key={outcome.kind}
              tabIndex={0}
              onMouseEnter={() => onHighlight(outcome.price)}
              onMouseLeave={() => onHighlight(null)}
              onFocus={() => onHighlight(outcome.price)}
              onBlur={() => onHighlight(null)}
            >
              <TableCell wrap>
                <span className="whitespace-nowrap">{outcomeName(outcome)} ·</span>{" "}
                <span className="font-mono whitespace-nowrap tabular-nums">{displayMoney(outcome.price)}</span>
              </TableCell>
              <TableCell numeric>{displayResult(outcome.option)}</TableCell>
              <TableCell numeric>{displayResult(outcome.premium)}</TableCell>
              {outcome.shares !== null && <TableCell numeric>{displayResult(outcome.shares)}</TableCell>}
              <TableCell numeric tone={toneOf(outcome.result)}>
                <span className="font-bold">{displayResult(outcome.result)}</span>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}
