import { useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { CompanyRoom } from "@/types";
import { companyKeys } from "../company-keys";

/** As empresas da sala, os setores e o que vale para quem quer fundar uma; o servidor entrega a sala nova por `companies_list_update`. */
export function useCompanies({ enabled = true }: { enabled?: boolean } = {}) {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: companyKeys.room(),
    queryFn: ({ signal }) => apiFetch<CompanyRoom>("/api/companies", { signal }),
    staleTime: 0,
    enabled,
  });

  useRealtime(
    "companies_list_update",
    (room) => {
      void applyRealtime<CompanyRoom>(queryClient, companyKeys.room(), room);
    },
    enabled,
  );

  return query;
}
