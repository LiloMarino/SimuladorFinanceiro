import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { useDebounce } from "use-debounce";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { MeasurePreview, ProposeMeasureRequest } from "@/types";

const MEASURE_PREVIEW_DEBOUNCE_MS = 300;

const sameRequest = (left: ProposeMeasureRequest | null, right: ProposeMeasureRequest | null) =>
  JSON.stringify(left) === JSON.stringify(right);

/** O que a medida rascunhada faz: aprovação, marca na régua, chance e quem tem os ativos. A prévia sai depois de 300 ms sem o pedido mudar. */
export function useMeasurePreview(request: ProposeMeasureRequest | null) {
  const [settled] = useDebounce(request, MEASURE_PREVIEW_DEBOUNCE_MS, { equalityFn: sameRequest });

  return useQuery({
    queryKey: queryKeys.measurePreview(settled ?? {}),
    queryFn: ({ signal }) =>
      apiFetch<MeasurePreview>("/api/government/measures/preview", { method: "POST", body: settled, signal }),
    enabled: request !== null && settled !== null,
    placeholderData: keepPreviousData,
  });
}
