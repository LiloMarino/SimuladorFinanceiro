/** Resposta que o roteiro dá a uma chamada da API: status e corpo JSON, como o servidor daria. */
export type GuidedAnswer = { status: number; body: unknown };

/**
 * Quem responde no lugar do servidor durante a partida guiada. `apiFetch` e `SocketClient` consultam o
 * transporte ativo: as telas, os hooks e o cache seguem os de sempre.
 */
export interface GuidedTransport {
  /** Responde a uma chamada HTTP com o quadro em cena. */
  request(path: string, init: { method: string; body: unknown }): GuidedAnswer;
  /** O motivo de o roteiro recusar a chamada, ou nulo quando ela cabe; não muda nada na partida. */
  check(path: string, init: { method: string; body: unknown }): string | null;
  /** Diz se o aviso do servidor real chega às telas; os avisos da sala e do lobby passam. */
  acceptsRealtime(event: string): boolean;
}

let active: GuidedTransport | null = null;
const listeners = new Set<() => void>();

export function setGuidedTransport(transport: GuidedTransport | null) {
  active = transport;
  listeners.forEach((listener) => listener());
}

export function guidedTransport() {
  return active;
}

/** Avisa quando o tutorial guiado liga ou desliga. */
export function subscribeGuidedTransport(listener: () => void) {
  listeners.add(listener);
  return () => void listeners.delete(listener);
}
