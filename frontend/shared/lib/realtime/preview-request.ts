import { eventAccountKey, type AccountKey } from "@/shared/lib/active-account";

/**
 * O pedido que está na tela: a conta em uso, o valor digitado (nulo é o total) e, na simulação de
 * empréstimo, o prazo e o banco.
 */
export type PreviewRequest = {
  account: AccountKey;
  amount: string | null;
  termMonths?: number;
  bankId?: number | null;
};

/** O que o aviso de uma prévia diz sobre o pedido que o gerou. */
type AnsweredRequest = {
  account: number | null;
  amount: string | null;
  term_months?: number;
  bank_id?: number | null;
};

/** O valor se compara como número: "100" e "100.00" são o mesmo. */
const sameAmount = (a: string | null, b: string | null) =>
  a === null || b === null ? a === b : Number(a) === Number(b);

/** O aviso vale para a tela quando responde ao pedido dela. */
export const answersRequest = (event: AnsweredRequest, { account, amount, termMonths, bankId }: PreviewRequest) =>
  eventAccountKey(event.account) === account &&
  sameAmount(event.amount, amount) &&
  (termMonths === undefined || event.term_months === termMonths) &&
  (bankId === undefined || event.bank_id === bankId);
