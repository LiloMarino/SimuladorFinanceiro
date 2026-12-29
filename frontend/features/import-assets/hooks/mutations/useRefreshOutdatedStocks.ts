import { useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { isOutdatedStock } from "@/shared/lib/series-coverage";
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
      // A fonte respondeu, mas ainda sem o pregão que falta: a ação segue desatualizada
      const waiting = items.filter((item) => item.imported && isOutdatedStock(item.imported.coverage)).length;
      if (waiting > 0) {
        const title = waiting === 1 ? "1 ação sem pregão novo" : `${waiting} ações sem pregão novo`;
        toast.info(title, {
          description: "O Yahoo Finance ainda não publicou os preços mais recentes. Tente de novo mais tarde.",
        });
      }
    },
    onError: (err) => toastApiError(err),
    onSettled: () => queryClient.invalidateQueries({ queryKey: queryKeys.seriesCoverage() }),
  });
}
