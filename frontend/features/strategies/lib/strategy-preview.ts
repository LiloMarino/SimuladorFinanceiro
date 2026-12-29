import { eventAccountKey, type AccountKey } from "@/shared/lib/active-account";
import { sameContent } from "@/shared/lib/utils/same-content";
import type { ParamValues } from "@/shared/lib/strategy-params";

/** O assunto do aviso do sinal, como o servidor o monta: o da configuração salva tem o seu, ao lado do rascunho. */
export const signalSubject = (key: string, ticker: string, saved: boolean) =>
  saved ? `${key}/${ticker}/saved` : `${key}/${ticker}`;

/** O aviso da visão vale para a tela quando responde à conta e aos parâmetros do pedido dela. */
export const answersView = (
  event: { account: number | null; params: ParamValues },
  account: AccountKey,
  params: ParamValues | null,
) => eventAccountKey(event.account) === account && sameContent(event.params, params);
