import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { useSettledValue } from "@/shared/hooks/useSettledValue";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { MeasurePreview, ProposeMeasureRequest } from "@/types";

const MEASURE_PREVIEW_DEBOUNCE_MS = 300;

/** O que a medida rascunhada faz: aprovação, marca na régua, chance e quem tem os ativos. A prévia sai depois de 300 ms sem o pedido mudar. */
export function useMeasurePreview(request: ProposeMeasureRequest | null) {
  const settled = useSettledValue(request, MEASURE_PREVIEW_DEBOUNCE_MS);

  return useQuery({
    queryKey: queryKeys.measurePreview(settled ?? {}),
    queryFn: ({ signal }) =>
      apiFetch<MeasurePreview>("/api/government/measures/preview", { method: "POST", body: settled, signal }),
    enabled: request !== null && settled !== null,
    placeholderData: keepPreviousData,
  });
}
