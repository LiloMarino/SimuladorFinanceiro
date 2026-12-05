import { toast } from "sonner";
import type ApiError from "@/shared/lib/models/ApiError";

/** Erro da API em toast: só a mensagem em português; o código HTTP fica na tela de erro e no cadastro. */
export function toastApiError(err: ApiError, options?: { id?: string | number }) {
  toast.error(err.message, options);
}
