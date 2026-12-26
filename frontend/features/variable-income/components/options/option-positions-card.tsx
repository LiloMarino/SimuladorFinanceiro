import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Spinner } from "@/shared/components/ui/spinner";
import { useSubmitOptionOrder } from "@/shared/hooks/mutations/useSubmitOptionOrder";
import { useTradeLock } from "@/shared/hooks/useTradeLock";
import { optionBreakEvenSentence, optionName, optionSentence, optionSide } from "@/shared/lib/derivative-text";
import { cn } from "@/shared/lib/utils";
import {
  displayMoney,
  displayQuantity,
  displayResult,
  displayShortDate,
  displaySignedPercent,
} from "@/shared/lib/utils/display";
import type { DerivativePositions } from "@/types";

type OptionPositionsCardProps = {
  ticker: string;
  /** As opções abertas da conta nesta ação */
  positions: DerivativePositions["options"];
};

/** As opções que a conta já tem na ação, cada uma com o que acontece no vencimento e o botão de fechar. */
export function OptionPositionsCard({ ticker, positions }: OptionPositionsCardProps) {
  const submit = useSubmitOptionOrder({ activeAccount: true });
  const locked = useTradeLock() !== null;

  // Fechar é a ordem contrária, do tamanho da posição
  const close = (position: DerivativePositions["options"][number]) =>
    submit.mutate({
      ticker: position.ticker,
      kind: position.kind,
      expiry: position.expiry,
      strike: position.strike,
      action: Number(position.quantity) > 0 ? "sell" : "buy",
      quantity: Math.abs(Number(position.quantity)),
    });

  return (
    <Card>
      <CardHeader>
        <CardTitle>Suas opções de {ticker}</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid gap-4">
          {positions.map((position) => {
            const result = Number(position.result);
            const bought = Number(position.quantity) > 0;
            const worth = Math.abs(Number(position.value));
            // O que a posição custou (comprada) ou rendeu (vendida) ao abrir
            const opened = Math.abs(Number(position.value) - result);
            const sessions = position.sessions_left;
            const breakEven = optionBreakEvenSentence(position);
            const closing =
              submit.isPending &&
              submit.variables.strike === position.strike &&
              submit.variables.kind === position.kind &&
              submit.variables.expiry === position.expiry;
            return (
              <div
                key={position.code}
                className="flex flex-wrap items-center gap-x-5 gap-y-2 border-t border-muted pt-4 first:border-t-0 first:pt-0"
              >
                {/* Nome e código */}
                <div className="grid min-w-40 flex-1 gap-0.5">
                  <span className="text-[13px] font-semibold">{optionName(position.kind, position.strike)}</span>
                  <span className="text-xs text-muted-foreground">
                    {position.code} · {displayQuantity(String(Math.abs(Number(position.quantity))))} opções
                  </span>
                  <span className="text-xs text-muted-foreground">{optionSide(position)}</span>
                </div>
                {/* Resultado */}
                <div className="grid min-w-44 flex-1 gap-0.5">
                  <span
                    className={cn(
                      "font-mono text-[13px] font-bold tabular-nums",
                      result < 0 && "text-destructive",
                      result > 0 && "text-success",
                    )}
                  >
                    {displayResult(position.result)}
                    {opened > 0 && ` (${displaySignedPercent(result / opened, 1)})`}
                  </span>
                  <span className="text-xs text-muted-foreground">
                    {bought ? "vale hoje" : "fechar hoje custa"} {displayMoney(worth)}
                  </span>
                  <span className="text-xs text-muted-foreground">
                    {bought ? "custou" : "você recebeu"} {displayMoney(opened)}
                  </span>
                </div>
                {/* Vencimento */}
                <div className="grid min-w-56 flex-[2] gap-0.5">
                  <span className="text-[13px]">
                    {optionSentence(position)} {breakEven}
                  </span>
                  <span className="text-xs text-muted-foreground">
                    {sessions === 1 ? "falta 1 pregão" : `faltam ${sessions} pregões`} · vence{" "}
                    {displayShortDate(position.expiry)}
                  </span>
                </div>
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
            );
          })}
        </div>
      </CardContent>
    </Card>
  );
}
