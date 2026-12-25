import { InfoHint } from "@/shared/components/info-hint";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Spinner } from "@/shared/components/ui/spinner";
import { useSubmitFutureOrder } from "@/shared/hooks/mutations/useSubmitFutureOrder";
import { useTradeLock } from "@/shared/hooks/useTradeLock";
import { futureHolding } from "@/shared/lib/derivative-text";
import { cn } from "@/shared/lib/utils";
import { displayDayMonth, displayResult } from "@/shared/lib/utils/display";
import type { DerivativePositions } from "@/types";
import { settlementBars } from "../lib/settlement-bars";

type Position = DerivativePositions["futures"][number];

/** A altura da maior barra, para cima ou para baixo */
const BAR_HEIGHT = 48;

/** O ganho ou a perda de cada pregão dos contratos abertos, com o botão de fechar cada posição. */
export function DailySettlementCard({ positions }: { positions: Position[] }) {
  const submit = useSubmitFutureOrder({ activeAccount: true });
  const locked = useTradeLock() !== null;

  // Fechar é a ordem contrária, do tamanho da posição
  const close = (position: Position) =>
    submit.mutate({
      contract: position.contract,
      expiry: position.expiry,
      action: Number(position.quantity) > 0 ? "sell" : "buy",
      quantity: Math.abs(Number(position.quantity)),
    });

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center gap-1">
          <CardTitle>Acerto de cada dia</CardTitle>
          <InfoHint label="O que é o acerto de cada dia" topic="futures-settlement">
            Todo fechamento, o ganho entra no caixa e a perda sai dele.
          </InfoHint>
        </div>
      </CardHeader>
      <CardContent>
        <div className="grid gap-5">
          {positions.length === 0 && (
            <p className="py-6 text-center text-[13px] text-muted-foreground">
              Você não tem contrato aberto. O ganho ou a perda de cada pregão aparece aqui.
            </p>
          )}
          {positions.map((position) => {
            const total = Number(position.settlements_total);
            const closing =
              submit.isPending &&
              submit.variables.contract === position.contract &&
              submit.variables.expiry === position.expiry;
            return (
              <section key={position.code} className="grid gap-3 border-t border-muted pt-3">
                <div className="flex flex-wrap items-center justify-end gap-3">
                  <span className="mr-auto text-[13px] text-muted-foreground">
                    {futureHolding(position.contract, position.quantity)} · {position.code} · desde{" "}
                    {displayDayMonth(position.opened_on)}
                  </span>
                  <b
                    className={cn(
                      "font-mono tabular-nums",
                      total < 0 && "text-destructive",
                      total > 0 && "text-success",
                    )}
                  >
                    {displayResult(position.settlements_total)}
                  </b>
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    disabled={locked || submit.isPending}
                    onClick={() => close(position)}
                  >
                    {closing && <Spinner />}
                    Fechar posição
                  </Button>
                </div>
                <SettlementBars settlements={position.settlements} />
              </section>
            );
          })}
        </div>
      </CardContent>
    </Card>
  );
}

/** Uma coluna por pregão: o ganho sobe do traço e a perda desce. */
function SettlementBars({ settlements }: { settlements: Position["settlements"] }) {
  if (settlements.length === 0) {
    return <p className="text-xs text-muted-foreground">O primeiro acerto cai no próximo fechamento.</p>;
  }

  const bars = settlementBars(settlements);

  return (
    <div className="grid gap-2">
      <ol aria-label="Acerto de cada pregão" className="grid grid-flow-col auto-cols-fr">
        {bars.map((bar) => {
          const label = (
            <span className="font-mono text-xs whitespace-nowrap tabular-nums">
              {displayResult(bar.value, { whole: true })}
            </span>
          );
          const height = Math.max(bar.size * BAR_HEIGHT, 2);
          return (
            <li key={bar.session} className="grid grid-rows-[68px_1px_68px_auto] justify-items-center">
              <div className="flex w-full flex-col items-center justify-end gap-0.5">
                {bar.value >= 0 && (
                  <>
                    {label}
                    <span aria-hidden className="w-full max-w-13 rounded-t-[3px] bg-success" style={{ height }} />
                  </>
                )}
              </div>
              <span aria-hidden className="w-full bg-input" />
              <div className="flex w-full flex-col items-center gap-0.5">
                {bar.value < 0 && (
                  <>
                    <span aria-hidden className="w-full max-w-13 rounded-b-[3px] bg-destructive" style={{ height }} />
                    {label}
                  </>
                )}
              </div>
              <span className="text-xs text-muted-foreground">{displayDayMonth(bar.session)}</span>
            </li>
          );
        })}
      </ol>
      {settlements.length > bars.length && (
        <p className="text-xs text-muted-foreground">
          Os últimos {bars.length} de {settlements.length} pregões; o total soma todos.
        </p>
      )}
    </div>
  );
}
