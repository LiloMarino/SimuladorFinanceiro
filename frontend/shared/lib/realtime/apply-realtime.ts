import type { Query, QueryClient, QueryKey } from "@tanstack/react-query";

type Merge = (current: unknown) => unknown;

/** Os avisos que chegaram com a leitura da chave em voo, na ordem em que vieram. */
const waiting = new WeakMap<Query, Merge[]>();

/**
 * Aplica o dado novo de um aviso do websocket na chave. A leitura HTTP em voo é cancelada
 * antes: uma resposta que saiu antes do aviso não chega depois dele e desfaz o que ele entregou.
 */
export async function applyRealtime<T>(client: QueryClient, queryKey: QueryKey, data: T): Promise<void> {
  await client.cancelQueries({ queryKey, exact: true });
  client.setQueryData<T>(queryKey, data);
}

/**
 * Aplica um aviso que acrescenta ao que a tela já tem (o ponto novo de uma série, os padrões
 * do último pregão, uma ordem do livro). `merge` devolve `null` quando o aviso não encaixa no
 * que a tela tem (um aviso se perdeu): a chave é lida de novo.
 *
 * A leitura em voo sempre termina, mesmo que ela demore mais que um pregão: os avisos que chegam
 * no meio dela esperam numa fila e são aplicados sobre a resposta. Por isso `merge` é idempotente:
 * a resposta pode já trazer o que o aviso acrescenta.
 */
export async function applyRealtimeDelta<T>(
  client: QueryClient,
  queryKey: QueryKey,
  merge: (current: T) => T | null,
): Promise<void> {
  const query = client.getQueryCache().find({ queryKey, exact: true });
  if (!query) return;

  const current = client.getQueryData<T>(queryKey);
  const reading = query.state.fetchStatus === "fetching";
  // Sem dado e sem leitura em voo, a chave ainda não foi pedida
  if (current === undefined && !reading) return;

  const next = current === undefined ? null : merge(current);
  if (next !== null) client.setQueryData<T>(queryKey, next);

  const queue = waiting.get(query);
  if (queue) {
    queue.push((base) => merge(base as T));
  } else if (reading || next === null) {
    await finishReading(client, query, (base) => merge(base as T));
  }
}

/** Espera a leitura da chave terminar e aplica sobre a resposta os avisos que chegaram durante ela. */
async function finishReading(client: QueryClient, query: Query, first: Merge): Promise<void> {
  const queue = [first];
  waiting.set(query, queue);
  try {
    do {
      // A leitura que sai agora já traz os avisos recebidos até aqui; a que estava em voo pode não trazer
      if (query.state.fetchStatus !== "fetching") queue.length = 0;
      await client.invalidateQueries({ queryKey: query.queryKey, exact: true }, { cancelRefetch: false });
    } while (query.isActive() && (query.state.fetchStatus === "fetching" || !replay(client, query, queue)));
  } finally {
    waiting.delete(query);
  }
}

/** Aplica a fila sobre a resposta; `false` quando algum aviso não encaixa e a chave precisa ser lida de novo. */
function replay(client: QueryClient, query: Query, queue: Merge[]): boolean {
  let data = query.state.data;
  if (data === undefined) return true;
  for (const merge of queue) {
    data = merge(data);
    if (data === null) return false;
  }
  if (queue.length > 0) client.setQueryData(query.queryKey, data);
  return true;
}
