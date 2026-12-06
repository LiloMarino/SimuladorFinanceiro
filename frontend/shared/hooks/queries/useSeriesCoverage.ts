import { useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import { useRealtime } from "@/shared/hooks/useRealtime";
import type { SeriesCoverage } from "@/types";

/** Cobertura das séries; quando a base de ativos muda (import_assets_update), relê toda a Central de dados. */
export function useSeriesCoverage() {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: queryKeys.seriesCoverage(),
    queryFn: ({ signal }) => apiFetch<SeriesCoverage[]>("/api/import-assets/coverage", { signal }),
  });

  // Toda chave da Central de dados nasce sob o prefixo import-assets
  useRealtime("import_assets_update", () => {
    void queryClient.invalidateQueries({ queryKey: queryKeys.importAssets() });
  });

  return query;
}
