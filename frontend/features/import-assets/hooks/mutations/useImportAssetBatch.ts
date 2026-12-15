import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { BatchImportItem, ImportBatchRequest } from "@/types";

export function useImportAssetBatch() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (req: ImportBatchRequest) =>
      apiFetch<BatchImportItem[]>("/api/import-assets/yfinance/batch", { method: "POST", body: req }),
    onSettled: () => queryClient.invalidateQueries({ queryKey: queryKeys.seriesCoverage() }),
  });
}
