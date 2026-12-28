import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useSettledValue } from "@/shared/hooks/useSettledValue";
import { useRealtime } from "@/shared/hooks/useRealtime";
import { applyRealtime } from "@/shared/lib/realtime/apply-realtime";
import type { FundDetails } from "@/types";
import { fundKeys } from "@/shared/hooks/fund-keys";
import { fetchPreviewOutcome, outcomeOfPreviewEvent, type PreviewOutcome } from "@/shared/lib/realtime/preview-outcome";
import { rateToBody } from "../../lib/fund-distribution";

type Audiences = NonNullable<FundDetails["audiences"]>;

const DEBOUNCE_MS = 250;

/**
 * O público das emissões com a gestora distribuindo `points` por cento do lucro; `null` sem prévia a mostrar.
 * O servidor guarda o último pedido e entrega a prévia nova por `fund_audiences_preview:{id}`.
 */
export function useFundAudiencesPreview(fundId: number, points: number | null) {
  const queryClient = useQueryClient();
  const settled = useSettledValue(points, DEBOUNCE_MS);
  const rate = rateToBody(settled ?? 0);
  const queryKey = fundKeys.audiencesPreview(fundId, rate);
  const active = points !== null && settled !== null;

  useRealtime(
    `fund_audiences_preview:${fundId}`,
    (event) => {
      if (Number(event.distribution_rate) !== Number(rate)) return;
      void applyRealtime<PreviewOutcome<Audiences>>(queryClient, queryKey, outcomeOfPreviewEvent(event));
    },
    active,
  );

  const { data, error, isPlaceholderData, refetch } = useQuery({
    queryKey,
    queryFn: ({ signal }) =>
      fetchPreviewOutcome<Audiences>(`/api/funds/${fundId}/distribution/preview?distribution_rate=${rate}`, {
        signal,
      }),
    enabled: active,
    placeholderData: keepPreviousData,
    staleTime: 0,
  });

  return {
    preview: data?.preview ?? undefined,
    refused: data?.refused ?? null,
    error,
    refetch,
    /** A tela ainda mostra a resposta de um valor anterior da régua */
    checking: settled !== points || isPlaceholderData,
  };
}
