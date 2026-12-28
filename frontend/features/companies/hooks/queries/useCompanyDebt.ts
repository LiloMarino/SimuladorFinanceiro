import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { useSimulationState } from "@/shared/hooks/queries/useSimulationState";
import type { CompanyDebt } from "@/types";
import { companyKeys } from "../company-keys";

/** A dívida da empresa: a nota, o quanto ela deve, o limite e as debêntures emitidas. */
export function useCompanyDebt(companyId: number, { enabled = true }: { enabled?: boolean } = {}) {
  const { data: simulation } = useSimulationState();
  const month = simulation?.current_date?.slice(0, 7) ?? "";

  return useQuery({
    queryKey: companyKeys.debt(companyId, month),
    queryFn: ({ signal }) => apiFetch<CompanyDebt>(`/api/companies/${companyId}/debt`, { signal }),
    enabled,
    // A venda da emissão anda a cada pregão: abrir a aba lê o que ela é agora
    staleTime: 0,
    placeholderData: (previous, query) => (query?.queryKey[2] === companyId ? previous : undefined),
  });
}
