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
export function useOrderTicketState(assetClass: AssetClass, prefill: OrderPrefill | undefined) {
  const [state, dispatch] = useReducer(orderTicketReducer, prefill, initialOrderTicketState);

  // Cada clique no livro preenche uma vez; a quantidade já digitada fica como está
  if (prefill && prefill.id !== state.appliedPrefill) dispatch({ type: "prefill", prefill });

  const sizing = orderTicketSizeOf(state, assetClass);
  const [request] = useDebounce({ action: state.action, ...sizing.size, limit_price: sizing.previewPrice }, 250);
  const requestMatches = previewRequestMatches(request, state.action, sizing.size, sizing.previewPrice);
  const ticket: OrderTicketDraft = { ...state, ...sizing, requestMatches };

  return { ticket, request, dispatch };
}
