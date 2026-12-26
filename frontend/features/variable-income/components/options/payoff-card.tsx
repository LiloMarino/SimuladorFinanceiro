import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { cn } from "@/shared/lib/utils";
import { displayDayMonth, displayMoney, displayResult } from "@/shared/lib/utils/display";
import type { OptionPreview } from "@/types";
import { outcomeAt, outcomeName, startingPrice } from "../../lib/option-payoff";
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
  // O preço final escolhido com o mouse no gráfico ou numa linha da tabela
  const [chosen, setChosen] = useState<number | null>(null);

  if (!preview) return <Skeleton className="h-80" />;

  const { payoff, sharesOnly } = shownPayoff(goal, preview);
  const reading = payoffReading(goal, preview);
  const expiry = displayDayMonth(preview.order.expiry);

  const lowest = Number(payoff?.outcomes[0]?.price);
  const highest = Number(payoff?.outcomes.at(-1)?.price);
  // O pregão muda a faixa de preços: a escolha vale enquanto estiver dentro dela
  const inRange = chosen !== null && chosen >= lowest && chosen <= highest;
  const pointed =
    payoff && outcomeAt(payoff, preview.spot, inRange ? chosen : startingPrice(payoff, preview.order.kind));

  return (
    <Card>
      <CardHeader>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <CardTitle>Quanto você ganha ou perde em {expiry}</CardTitle>
          {sharesOnly && (
            <div className="flex flex-wrap items-center gap-3 text-xs text-muted-foreground">
              <span className="inline-flex items-center gap-1.5">
                <span aria-hidden className="h-0.5 w-4 bg-primary" />
                {`ações com a ${preview.order.action === "buy" ? "proteção" : "venda"}`}
              </span>
              <span className="inline-flex items-center gap-1.5">
                <span aria-hidden className="w-4 border-t-2 border-dashed border-faint-foreground" />
                só as ações
              </span>
            </div>
          )}
        </div>
      </CardHeader>
      <CardContent>
        <div className="grid gap-3">
          {payoff && pointed ? (
            <>
              {reading && <p className="text-sm">{reading}</p>}
              <PointedSentence ticker={ticker} {...pointed} />
              <PayoffChart
                payoff={payoff}
                sharesOnly={sharesOnly}
                spot={preview.spot}
                priceTitle={`Preço de ${ticker} em ${expiry}`}
                pointed={pointed}
                onPoint={setChosen}
              />
              <OutcomeTable
                ticker={ticker}
                buying={preview.order.action === "buy"}
                withShares={sharesOnly !== null}
                outcomes={payoff.outcomes}
                pointed={pointed.price}
                onPoint={setChosen}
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

/** O final apontado, por extenso: "Se PETR4 terminar em R$ 36,05 (sobe 20%), você ganha R$ 1.745,00". */
function PointedSentence({ ticker, price, result, name }: { ticker: string } & ReturnType<typeof outcomeAt>) {
  const amount = displayMoney(Math.abs(result));
  const tone = result > 0 ? "text-success" : result < 0 ? "text-destructive" : undefined;
  return (
    <p className="rounded-lg bg-muted px-3.5 py-2.5 text-sm">
      Se {ticker} terminar em <span className="font-mono tabular-nums">{displayMoney(price)}</span> ({name}),{" "}
      <strong className={cn("text-base font-semibold", tone)}>
        {result > 0 ? `você ganha ${amount}` : result < 0 ? `você perde ${amount}` : "você empata"}
      </strong>
    </p>
  );
}

type OutcomeTableProps = {
  ticker: string;
  buying: boolean;
  withShares: boolean;
  outcomes: Payoff["outcomes"];
  /** O preço apontado, cuja linha fica marcada */
  pointed: number;
  onPoint: (price: number) => void;
};

const toneOf = (value: string) => (Number(value) > 0 ? "success" : Number(value) < 0 ? "destructive" : undefined);

/** Um final por linha, com as parcelas que somam o resultado. */
function OutcomeTable({ ticker, buying, withShares, outcomes, pointed, onPoint }: OutcomeTableProps) {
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
              data-state={Number(outcome.price) === pointed ? "selected" : undefined}
              onMouseEnter={() => onPoint(Number(outcome.price))}
              onFocus={() => onPoint(Number(outcome.price))}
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
