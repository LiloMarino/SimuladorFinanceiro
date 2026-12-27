import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { bankKeys } from "@/shared/hooks/bank-keys";
import { useSimulationState } from "@/shared/hooks/queries/useSimulationState";
import type { BankHistory } from "@/types";

/** Os meses fechados e o ROE. O mês fecha na virada: a chave leva o mês corrente da partida. */
export function useBankMonths(bankId: number) {
  const { data: simulation } = useSimulationState();
  const month = simulation?.current_date?.slice(0, 7) ?? "";

  return useQuery({
    queryKey: bankKeys.months(bankId, month),
    queryFn: ({ signal }) => apiFetch<BankHistory>(`/api/banks/${bankId}/months`, { signal }),
    placeholderData: (previous) => previous,
  });
}
