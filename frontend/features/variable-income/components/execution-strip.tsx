import { CircleCheck } from "lucide-react";
import { Alert, AlertAction, AlertDescription } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { OrderFill } from "../lib/order-ticket-state";

type ExecutionStripProps = {
  fill: OrderFill;
  ticker: string;
  /** A saída em par só se oferece quando há ações livres (compra) ou vendido sem recompra (venda) para protegê-la */
  canProgramExit: boolean;
  onProgramExit: () => void;
};

/** O aviso da compra ou da venda que acabou de executar, com o atalho para armar a saída dela. */
export function ExecutionStrip({ fill, ticker, canProgramExit, onProgramExit }: ExecutionStripProps) {
  return (
    <Alert variant="success" size="sm">
      <CircleCheck />
      <AlertDescription>
        {fill.action === "buy" ? "Comprou" : "Vendeu"}{" "}
        <b className="text-foreground">
          {displayQuantity(fill.quantity)} {ticker}
        </b>{" "}
        a <b className="font-mono text-foreground">{displayMoney(fill.price)}</b>
      </AlertDescription>
      {canProgramExit && (
        <AlertAction>
          <Button type="button" variant="outline" size="sm" onClick={onProgramExit}>
            Programar saída
          </Button>
        </AlertAction>
      )}
    </Alert>
  );
}
