import type { GuidedAnswer } from "@/shared/lib/guided-transport";

export const ok = (body: unknown): GuidedAnswer => ({ status: 200, body });

/** A recusa que a tela mostra como erro da API, com o motivo. */
export const refusal = (message: string): GuidedAnswer => ({ status: 409, body: { message } });
