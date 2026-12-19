import { useReducer } from "react";
import { useDebounce } from "use-debounce";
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
) {
  const [state, dispatch] = useReducer(orderTicketReducer, prefill, initialOrderTicketState);

  // Cada clique no livro preenche uma vez; a quantidade já digitada fica como está
  if (prefill && prefill.id !== state.appliedPrefill) dispatch({ type: "prefill", prefill });

  const sizing = orderTicketSizeOf(state, assetClass, exitBase);
  // A venda pode passar do que se tem e a compra pede margem; só a conta pessoal opera assim
  // A saída em par vende só as ações livres: a prévia dela não passa do que se tem
  const leveraged = canLeverage && !state.oco && (state.action === "sell" || state.margin);
  const [request] = useDebounce(
    { action: state.action, ...sizing.size, limit_price: sizing.previewPrice, leveraged },
    250,
  );
  const requestMatches = previewRequestMatches(request, state.action, sizing.size, sizing.previewPrice, leveraged);
  const ticket: OrderTicketDraft = { ...state, ...sizing, requestMatches, leveraged };

  return { ticket, request, dispatch };
}
