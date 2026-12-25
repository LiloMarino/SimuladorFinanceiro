import type { ZodType } from "zod";
import { handleApiResponse } from "@/shared/lib/utils/api";
import ApiError, { defaultErrorMessage, NETWORK_ERROR_STATUS } from "@/shared/lib/models/ApiError";
import { accountHeaders, getSelectedFundId, hasAccountChoice } from "@/shared/lib/active-account";
import { queryClient } from "@/shared/lib/queryClient";
import { queryKeys } from "@/shared/lib/queryKeys";
import { guidedTransport } from "@/shared/lib/guided-transport";
import type { FundAccount, SimulationInfo } from "@/types";

export interface ApiFetchInit<R = unknown> {
  readonly method?: "GET" | "POST" | "PUT" | "DELETE" | "PATCH";
  readonly body?: unknown;
  readonly headers?: Record<string, string> | undefined;
  readonly responseSchema?: ZodType<R>;
  readonly signal?: AbortSignal | undefined;
  /** A chamada sai pela conta em uso (X-Account); sem a marca ela é da carteira pessoal. */
  readonly activeAccount?: boolean;
}

/** Cabeçalho da conta escolhida na partida em curso (só existe com Gestoras ou Governo ligados). */
function currentAccountHeaders() {
  const match = queryClient.getQueryData<SimulationInfo>(queryKeys.simulationStatus())?.simulation;
  if (!match || !hasAccountChoice(match)) return {};
  return accountHeaders(getSelectedFundId(match.id), queryClient.getQueryData<FundAccount[]>(queryKeys.fundAccounts()));
}

/**
 * Fetch + handleApiResponse num único ponto, usado dentro de todo
 * queryFn/mutationFn do TanStack Query. `body` pode ser um objeto
 * serializável (vira JSON) ou uma instância de FormData (enviada crua).
 */
export async function apiFetch<R = unknown>(path: string, init: ApiFetchInit<R> = {}): Promise<R> {
  const { method = "GET", body, headers, responseSchema, signal, activeAccount = false } = init;
  const isFormData = body instanceof FormData;
  // Só leituras têm timeout: uma compra enviada pode ter sido executada mesmo
  // se a conexão cair e não deve ser reenviada automaticamente.
  const readOnly = method === "GET" || path.endsWith("/order-preview");
  const requestSignal = readOnly ? AbortSignal.any([...(signal ? [signal] : []), AbortSignal.timeout(30_000)]) : signal;

  // Na partida guiada o roteiro responde no lugar do servidor, pelo mesmo caminho de erro e de sucesso
  const guided = guidedTransport();
  let res: Response;
  try {
    if (guided) {
      const fundId = activeAccount ? currentAccountHeaders()["X-Account"] : undefined;
      const answer = guided.request(path, { method, body, account: fundId === undefined ? undefined : Number(fundId) });
      return await handleApiResponse<R>(
        new Response(answer.body === undefined ? null : JSON.stringify(answer.body), { status: answer.status }),
        responseSchema,
      );
    }
    res = await fetch(path, {
      method,
      credentials: "include",
      signal: requestSignal ?? null,
      headers: {
        ...(isFormData ? {} : { "Content-Type": "application/json" }),
        ...(activeAccount ? currentAccountHeaders() : {}),
        ...(headers ?? {}),
      },
      body: body === undefined ? null : isFormData ? body : JSON.stringify(body),
    });
    return await handleApiResponse<R>(res, responseSchema);
  } catch (err) {
    // Cancelamento segue como está; o resto é a requisição que não chegou ao servidor
    if (signal?.aborted) throw err;
    if (err instanceof ApiError) throw err;
    if (guided) {
      console.error(err);
      throw new ApiError("O tutorial travou. Encerre e comece de novo.", 500, null);
    }
    if (requestSignal?.aborted) throw new ApiError("O servidor demorou para responder. Tente novamente.", 408, null);
    throw new ApiError(defaultErrorMessage(NETWORK_ERROR_STATUS), NETWORK_ERROR_STATUS, null);
  }
}
