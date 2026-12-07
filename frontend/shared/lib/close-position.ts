import { quantityToInput } from "@/shared/lib/utils/format";
import type { OrderAction, Position } from "@/types";

/** A ordem que desfaz a operação alavancada: o lado oposto ao da posição e a quantidade inteira dela. */
export type ClosePosition = {
  action: OrderAction;
  /** A quantidade como o campo da boleta a mostra */
  quantity: string;
};

/** O encerramento da posição: recompra a vendida a descoberto, vende a comprada com margem; nulo sem operação alavancada. */
export function closePositionOf(
  position: Pick<Position, "size" | "leverage"> | null | undefined,
): ClosePosition | null {
  if (!position?.leverage) return null;
  return {
    action: position.leverage.side === "short" ? "buy" : "sell",
    quantity: quantityToInput(Math.abs(Number(position.size)), false),
  };
}
