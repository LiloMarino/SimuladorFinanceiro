import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import type { CompanyDebt } from "@/types";
import { companyKeys } from "../company-keys";

/** A dívida da empresa: a nota, o quanto ela deve, o limite e as debêntures emitidas. */
export function useCompanyDebt(companyId: number, { enabled = true }: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: companyKeys.debt(companyId),
    queryFn: ({ signal }) => apiFetch<CompanyDebt>(`/api/companies/${companyId}/debt`, { signal }),
    enabled,
  });
}
