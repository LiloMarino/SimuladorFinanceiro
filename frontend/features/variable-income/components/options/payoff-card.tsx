import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { cn } from "@/shared/lib/utils";
import { displayDayMonth, displayMoney, displayMoneyWhole, displayResult } from "@/shared/lib/utils/display";
import type { OptionPreview } from "@/types";
import { shownPayoff } from "../../lib/option-ticket-text";
import type { OptionGoal } from "../../lib/option-goals";
import { PayoffChart } from "./payoff-chart";

/** Preço redondo sai sem os centavos ("R$ 24"). */
const priceLabel = (price: number) => (Number.isInteger(price) ? displayMoneyWhole(price) : displayMoney(price));

type PayoffCardProps = {
  ticker: string;
  goal: OptionGoal;
  /** A prévia da ordem na tela; `undefined` enquanto a primeira é conferida */
  preview: OptionPreview | undefined;
};

/** Como a ordem termina no vencimento: o gráfico e cinco preços da ação com o resultado de cada um. */
export function PayoffCard({ ticker, goal, preview }: PayoffCardProps) {
  if (!preview) return <Skeleton className="h-80" />;

  const { payoff, sharesOnly } = shownPayoff(goal, preview);

  return (
    <Card>
      <CardHeader>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <CardTitle>Como termina em {displayDayMonth(preview.order.expiry)}</CardTitle>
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
              <PayoffChart payoff={payoff} sharesOnly={sharesOnly} spot={preview.spot} priceLabel={priceLabel} />
              {/* Resultado por preço */}
              <dl className="grid grid-cols-5 divide-x divide-border rounded-lg border border-border">
                {payoff.outcomes.map(({ price, result }) => (
                  <div key={price} className="grid justify-items-center gap-0.5 px-1 py-2.5">
                    <dt className="text-center text-xs text-muted-foreground">
                      {ticker} a {priceLabel(Number(price))}
                    </dt>
                    <dd
                      className={cn(
                        "font-mono text-[13px] font-bold tabular-nums",
                        Number(result) < 0 && "text-destructive",
                        Number(result) > 0 && "text-success",
                      )}
                    >
                      {displayResult(result, { whole: true })}
                    </dd>
                  </div>
                ))}
              </dl>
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
