import { eventAccountKey, type AccountKey } from "@/shared/lib/active-account";

/** O pedido que está na tela: a conta em uso, o valor digitado e, na simulação, o prazo e o banco. */
export type QuoteRequest = { account: AccountKey; amount: string; termMonths?: number; bankId?: number | null };

/** O que o aviso de uma prévia de crédito diz sobre o pedido que o gerou. */
type AnsweredRequest = { account: number | null; amount: string; term_months?: number; bank_id?: number | null };

/** O aviso vale para a tela quando responde ao pedido dela; o valor se compara como número ("100" e "100.00" são o mesmo). */
export const answersRequest = (event: AnsweredRequest, { account, amount, termMonths, bankId }: QuoteRequest) =>
  eventAccountKey(event.account) === account &&
  Number(event.amount) === Number(amount) &&
  (termMonths === undefined || event.term_months === termMonths) &&
  (bankId === undefined || event.bank_id === bankId);
