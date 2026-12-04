import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { ShareLending } from "@/types";

export function useSetShareLending() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (body: ShareLending) => apiFetch<ShareLending>("/api/settings/share-lending", { method: "PUT", body }),
    onSuccess: (lending) => {
      queryClient.setQueryData(queryKeys.shareLending(), lending);
    },
    onError: (err) => toastApiError(err),
  });
}
