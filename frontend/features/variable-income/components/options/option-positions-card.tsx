import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Spinner } from "@/shared/components/ui/spinner";
import { useSubmitOptionOrder } from "@/shared/hooks/mutations/useSubmitOptionOrder";
import { useTradeLock } from "@/shared/hooks/useTradeLock";
import { optionName, optionSentence, optionSide } from "@/shared/lib/derivative-text";
import { cn } from "@/shared/lib/utils";
import { displayQuantity, displayResult, displayShortDate } from "@/shared/lib/utils/display";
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
          {positions.length === 0 && <p className="text-xs text-muted-foreground">Você não tem opções de {ticker}.</p>}
          {positions.map((position) => {
            const result = Number(position.result);
            const closing =
              submit.isPending &&
              submit.variables.strike === position.strike &&
              submit.variables.kind === position.kind &&
              submit.variables.expiry === position.expiry;
            return (
              <div
                key={position.code}
                className="grid justify-items-start gap-1.5 border-t border-muted pt-3 first:border-t-0 first:pt-0"
              >
                <div className="flex w-full justify-between gap-3 text-[13px] font-semibold">
                  <span>{optionName(position.kind, position.strike)}</span>
                  <span
                    className={cn(
                      "font-mono tabular-nums",
                      result < 0 && "text-destructive",
                      result > 0 && "text-success",
                    )}
                  >
                    {displayResult(position.result)}
                  </span>
                </div>
                <p className="text-xs text-muted-foreground">
                  {optionSide(position)} · {displayQuantity(String(Math.abs(Number(position.quantity))))} · vence{" "}
                  {displayShortDate(position.expiry)}
                </p>
                <p className="text-[13px]">{optionSentence(position)}</p>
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
