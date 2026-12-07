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

/** O que a Carteira leva na navegação para a página do ativo abrir a boleta já preenchida. */
export type ClosePositionState = { close: ClosePosition };

export const closePositionStateOf = (close: ClosePosition): ClosePositionState => ({ close });

/** Lê o estado da navegação; qualquer outro formato é uma abertura comum da página. */
export function closePositionFromState(state: unknown): ClosePosition | null {
  if (typeof state !== "object" || state === null || !("close" in state)) return null;
  const { close } = state;
  if (typeof close !== "object" || close === null) return null;
  const { action, quantity } = close as Partial<ClosePosition>;
  if ((action !== "buy" && action !== "sell") || typeof quantity !== "string") return null;
  return { action, quantity };
}
