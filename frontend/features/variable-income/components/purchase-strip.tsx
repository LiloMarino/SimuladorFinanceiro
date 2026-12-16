import { CircleCheck } from "lucide-react";
import { Alert, AlertAction, AlertDescription } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { OrderPurchase } from "../lib/order-ticket-state";

type PurchaseStripProps = {
  purchase: OrderPurchase;
  ticker: string;
  /** A saída em par só se oferece quando há ações livres para protegê-la */
  canProgramExit: boolean;
  onProgramExit: () => void;
};

/** O aviso da compra que acabou de executar, com o atalho para armar a saída dela. */
export function PurchaseStrip({ purchase, ticker, canProgramExit, onProgramExit }: PurchaseStripProps) {
  return (
    <Alert variant="success" size="sm">
      <CircleCheck />
      <AlertDescription>
        Comprou{" "}
        <b className="text-foreground">
          {displayQuantity(purchase.quantity)} {ticker}
        </b>{" "}
        a <b className="font-mono text-foreground">{displayMoney(purchase.price)}</b>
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
