import { ErrorState } from "@/shared/components/error-state";
import { FundSection } from "@/shared/components/fund-section";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricHint } from "@/shared/components/metric-hint";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { useIsGuided } from "@/shared/hooks/useIsGuided";
import { FUND_AUDIENCES } from "@/shared/lib/fund-metrics";
import { cn } from "@/shared/lib/utils";
import { displayPercent } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";
import { useFundAudiencesPreview } from "../hooks/queries/useFundAudiencesPreview";
import { AUDIENCE_LABELS, attractedText, audienceReason } from "../lib/fund-audiences";
import { rateToBody, rateToPoints } from "../lib/fund-distribution";

type FundAudiencesCardProps = {
  fund: FundDetails;
  /** A parte distribuída que o gestor está escolhendo na régua, em pontos; sem ela, o card só mostra hoje */
  draft?: number;
};

/** O card dos públicos da sobra: quem a gestora mais atrai, hoje e com a parte distribuída escolhida, e a divisão do dinheiro. */
export function FundAudiencesCard({ fund, draft }: FundAudiencesCardProps) {
  // A partida guiada só responde o que o roteiro gravou: ali o card mostra hoje
  const guided = useIsGuided();
  const today = rateToPoints(fund.distribution_rate);
  const points = draft !== undefined && draft !== today && !guided ? draft : null;
  const preview = useFundAudiencesPreview(fund.id, fund.audiences ? points : null);
  const { audiences } = fund;
  if (!audiences) return null;

  return (
    <FundSection title={FUND_AUDIENCES.label} action={<MetricHint metric={FUND_AUDIENCES} />}>
      <div>
        <AttractedRow
          label={points === null ? "Mais atraído por esta gestora" : `Mais atraído hoje, com ${today}%`}
          fund={fund}
          audiences={audiences}
        />

        {/* Prévia com a parte distribuída da régua */}
        {points !== null &&
          (preview.error ? (
            <ErrorState
              title="Não deu para calcular a prévia"
              error={preview.error}
              onRetry={() => void preview.refetch()}
            />
          ) : preview.preview ? (
            <AttractedRow
              label={`Com ${points}%`}
              fund={{ ...fund, distribution_rate: rateToBody(points) }}
              audiences={preview.preview}
              className={cn(preview.checking && "opacity-55")}
            />
          ) : preview.refused ? (
            <p className="border-t border-muted py-1.75 text-[13px] text-muted-foreground">{preview.refused}</p>
          ) : (
            <Skeleton className="my-1.75 h-10" />
          ))}
        {points !== null && (
          <p className="pb-1.75 text-xs text-muted-foreground">
            Quem busca renda olha o que a cota pagou nos últimos 12 meses: esse lado só muda conforme saem os próximos
            rendimentos.
          </p>
        )}

        {/* Divisão do dinheiro */}
        <KeyValueRow
          label={`${AUDIENCE_LABELS.income}: parte do dinheiro hoje`}
          value={displayPercent(audiences.income_share, 0)}
        />
        <KeyValueRow
          label={`${AUDIENCE_LABELS.growth}: parte do dinheiro hoje`}
          value={displayPercent(1 - audiences.income_share, 0)}
        />
      </div>
    </FundSection>
  );
}

type AttractedRowProps = {
  label: string;
  /** A gestora com as taxas e a parte distribuída que a frase do motivo cita */
  fund: FundDetails;
  audiences: NonNullable<FundDetails["audiences"]>;
  className?: string;
};

/** O público que a gestora mais atrai e o que afasta o outro. */
function AttractedRow({ label, fund, audiences, className }: AttractedRowProps) {
  return (
    <KeyValueRow
      label={label}
      value={attractedText(audiences)}
      note={audienceReason({ ...fund, audiences }) ?? undefined}
      {...(className ? { className } : {})}
    />
  );
}
