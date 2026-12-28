import { useReducer } from "react";
import { useSettledValue } from "@/shared/hooks/useSettledValue";
import type { AssetClass } from "@/types";
import {
  initialOrderTicketState,
  orderTicketReducer,
  orderTicketSizeOf,
  previewRequestMatches,
  type OrderPrefill,
  type OrderTicketDraft,
} from "../lib/order-ticket-state";

/**
 * O estado da boleta e a conta do tamanho da ordem. `request` é o pedido que a prévia consulta,
 * atrasado enquanto o jogador digita; `ticket.requestMatches` diz se ele já alcançou o que está na tela.
 */
export function useOrderTicketState(
  assetClass: AssetClass,
  prefill: OrderPrefill | undefined,
  canLeverage: boolean,
  /** O preço médio da posição: a base do alvo e da proteção em %; nulo sem posição */
  exitBase: number | null = null,
  /** Último fechamento: a base do alvo e da proteção em % quando a ordem a mercado leva a saída anexada */
  todayPrice = 0,
  /** A conta e o ativo aceitam a saída anexada à ordem de entrada */
  canAttachExit = false,
) {
  const [state, dispatch] = useReducer(orderTicketReducer, prefill, initialOrderTicketState);

  // Cada clique no livro preenche uma vez; a quantidade já digitada fica como está
  if (prefill && prefill.id !== state.appliedPrefill) dispatch({ type: "prefill", prefill });

  // A saída anexada vale na compra, e na venda a descoberto, que vão ao livro na hora e só na conta que a aceita
  const attachExit =
    state.withExit && canAttachExit && !state.triggered && !state.oco && (state.action === "buy" || canLeverage);
  const current = attachExit === state.withExit ? state : { ...state, withExit: attachExit };
  const sizing = orderTicketSizeOf(current, assetClass, exitBase, todayPrice);
  // A venda pode passar do que se tem e a compra pede margem; só a conta pessoal opera assim
  // A saída em par vende só as ações livres: a prévia dela não passa do que se tem
  const leveraged = canLeverage && !state.oco && (state.action === "sell" || state.margin);
  const request = useSettledValue(
    { action: state.action, ...sizing.size, limit_price: sizing.previewPrice, leveraged },
    250,
  );
  const requestMatches = previewRequestMatches(request, state.action, sizing.size, sizing.previewPrice, leveraged);
  const ticket: OrderTicketDraft = { ...current, ...sizing, requestMatches, leveraged };

  return { ticket, request, dispatch };
}
