import { useQuery } from "@tanstack/react-query";
import { useCan } from "@/shared/hooks/useCan";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { GeneratedFuture } from "@/types";

/** Os controles do futuro gravado; `null` quando a base ainda não tem um. Só quem importa dados os lê. */
export function useGeneratedFuture() {
  const canImport = useCan("IMPORT_DATA");
  return useQuery({
    queryKey: queryKeys.generatedFuture(),
    queryFn: ({ signal }) => apiFetch<GeneratedFuture | null>("/api/import-assets/future", { signal }),
    enabled: canImport,
  });
}
