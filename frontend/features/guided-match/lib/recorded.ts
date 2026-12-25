import type { GuidedFrame, RecordedRoute } from "./script-types";

type ResponseOf<P extends RecordedRoute["path"]> = Extract<RecordedRoute, { path: P }>["response"];

/**
 * Resposta gravada de uma rota no quadro `cursor`: a última que um quadro até ele trouxe, no formato da rota
 * `path`, na conta de `account` (ausente na carteira pessoal).
 */
export function recordedResponse<P extends RecordedRoute["path"]>(
  frames: readonly GuidedFrame[],
  cursor: number,
  path: P,
  url: string,
  account?: number,
): ResponseOf<P> | undefined;
export function recordedResponse(
  frames: readonly GuidedFrame[],
  cursor: number,
  path: string,
  url: string,
  account?: number,
): unknown {
  for (let index = cursor; index >= 0; index -= 1) {
    const found = frames[index]?.routes.find(
      (route) => route.path === path && route.url === url && route.account === account,
    );
    if (found) return found.response;
  }
  return undefined;
}
