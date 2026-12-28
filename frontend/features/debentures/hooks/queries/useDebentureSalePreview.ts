import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { useSettledValue } from "@/shared/hooks/useSettledValue";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { DebentureSalePreview } from "@/types";

/** O que vender o valor digitado faz hoje: a curva, o preço do dia, o imposto e o que entra no caixa. */
export function useDebentureSalePreview(id: string, amount: string) {
  const debouncedAmount = useSettledValue(amount || "0", 300);
  return useQuery({
    queryKey: queryKeys.debentureSalePreview(id, debouncedAmount),
    queryFn: ({ signal }) =>
      apiFetch<DebentureSalePreview>(
        `/api/debentures/${id}/sale-preview?amount=${encodeURIComponent(debouncedAmount)}`,
        { signal, activeAccount: true },
      ),
    placeholderData: keepPreviousData,
    enabled: Number(debouncedAmount) > 0,
  });
}
