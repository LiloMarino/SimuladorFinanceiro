import { useMutation } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { Role } from "@/types";

/** Promove ou rebaixa uma pessoa da sala; quem muda o cartão é o evento player_role. */
export function useSetPlayerRole() {
  return useMutation({
    mutationFn: ({ nickname, role }: { nickname: string; role: Role }) =>
      apiFetch<void>(`/api/simulation/players/${encodeURIComponent(nickname)}/role`, {
        method: "PUT",
        body: { role },
      }),
    onError: (err) => toastApiError(err),
  });
}
