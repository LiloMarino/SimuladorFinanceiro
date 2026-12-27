import { useQuery } from "@tanstack/react-query";
import { useDebounce } from "use-debounce";
import { apiFetch } from "@/shared/lib/api/apiFetch";
import { bankKeys } from "@/shared/hooks/bank-keys";
import type { BankCapturePreview, BankProduct } from "@/types";

/** Quanto o público quer ter num título à taxa digitada; `rate` é fração do CDI e nula enquanto inválida. */
export function useCapturePreview(bankId: number, product: BankProduct, rate: number | null) {
  const [settled] = useDebounce(rate, 300);

  return useQuery({
    queryKey: bankKeys.capturePreview(bankId, product, settled ?? 0),
    queryFn: ({ signal }) =>
      apiFetch<BankCapturePreview>(`/api/banks/${bankId}/capture-preview?product=${product}&rate=${settled}`, {
        signal,
      }),
    enabled: settled !== null,
    staleTime: 0,
    placeholderData: (previous) => previous,
  });
}
