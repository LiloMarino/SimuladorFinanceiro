import { useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { toastApiError } from "@/shared/notifications/toast-api-error";
import type { BatchImportItem } from "@/types";

export function useRefreshOutdatedStocks() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (tickers: string[]) =>
      apiFetch<BatchImportItem[]>("/api/import-assets/yfinance/batch", {
        method: "POST",
        body: { tickers, overwrite: false },
      }),
    onSuccess: (items) => {
      const notUpdated = items.filter((item) => item.outcome !== "imported").map((item) => item.ticker);
      if (notUpdated.length > 0) {
        const title = notUpdated.length === 1 ? "1 ação não atualizou" : `${notUpdated.length} ações não atualizaram`;
        toast.warning(title, { description: notUpdated.join(", ") });
      }
    },
    onError: (err) => toastApiError(err),
    onSettled: () => queryClient.invalidateQueries({ queryKey: queryKeys.seriesCoverage() }),
  });
}
