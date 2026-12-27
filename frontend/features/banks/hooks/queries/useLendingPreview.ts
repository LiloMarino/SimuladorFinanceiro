import { useQuery } from "@tanstack/react-query";
import { useDebounce } from "use-debounce";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { bankKeys } from "@/shared/hooks/bank-keys";
import { useSimulationState } from "@/shared/hooks/queries/useSimulationState";
import type { BankLendingPreview } from "@/types";

/** O juro de cada nota hoje com o desconto digitado e o caixa que a reserva separa; o desconto é nulo enquanto
 * é inválido. Os dois são frações. */
export function useLendingPreview(bankId: number, discount: string | null, reserve: string) {
  const { data: simulation } = useSimulationState();
  const [settled] = useDebounce(discount === null ? null : `discount=${discount}&reserve=${reserve}`, 300);

  return useQuery({
    queryKey: bankKeys.lendingPreview(bankId, settled ?? "", simulation?.current_date ?? ""),
    queryFn: ({ signal }) =>
      apiFetch<BankLendingPreview>(`/api/banks/${bankId}/lending-preview?${settled}`, { signal }),
    enabled: settled !== null,
    placeholderData: (previous) => previous,
  });
}
