import { useState, type ReactNode } from "react";
import { ErrorState } from "@/shared/components/error-state";
import { FundSection } from "@/shared/components/fund-section";
import { MetricLabel } from "@/shared/components/metric-hint";
import { StackedBar } from "@/shared/components/stacked-bar";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { useIsGuided } from "@/shared/hooks/useIsGuided";
import { FUND_AUDIENCES } from "@/shared/lib/fund-metrics";
import { RISK_TYPE_LABEL } from "@/shared/lib/fund-risk";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";
import { useFundAudiencesPreview } from "../hooks/queries/useFundAudiencesPreview";
import {
  AUDIENCE_LABELS,
  INVESTOR_MONEY_COLORS,
  audienceReasons,
  investedPlaces,
  leftoverLead,
  leftoverPer100,
} from "../lib/fund-audiences";
import { rateToPoints } from "../lib/fund-distribution";
import { FreeMoneyDonut, InvestorReachDonut } from "./investor-money-donut";

type FundAudiencesCardProps = {
  fund: FundDetails;
  /** A parte distribuída que o gestor está escolhendo na régua, em pontos; sem ela, o card só mostra hoje */
  draft?: number;
};

type MoneyView = "free" | "reach";

/** O card do público das emissões: o dinheiro que a gestora alcança e quanto de uma sobra ele compra. */
export function FundAudiencesCard({ fund, draft }: FundAudiencesCardProps) {
  const [view, setView] = useState<MoneyView>("free");
  const { audiences, investor_money: money } = fund;
  if (!audiences) return null;

  const mine = fund.my_role !== "viewer";
  const riskType = fund.leverage.risk_type;

  return (
    <FundSection
      title={<MetricLabel metric={FUND_AUDIENCES} />}
      action={
        money && (
          <ToggleGroup
            variant="segmented"
            size="xs"
            aria-label="O que a rosca mostra"
            value={[view]}
            onValueChange={([value]) => value && setView(value as MoneyView)}
          >
            <ToggleGroupItem value="free">{mine ? "Para você" : "Para ela"}</ToggleGroupItem>
            <ToggleGroupItem value="reach">Geral</ToggleGroupItem>
          </ToggleGroup>
        )
      }
    >
      <div className="@container grid gap-4">
        {money &&
          (view === "free" ? (
            <FreeMoneyDonut money={money} riskType={riskType} mine={mine} />
          ) : (
            <InvestorReachDonut money={money} riskType={riskType} mine={mine} />
          ))}
        <div className={cn("grid gap-2.5", money && "border-t pt-4")}>
          <LeftoverSales fund={fund} audiences={audiences} draft={draft} />
        </div>
      </div>
    </FundSection>
  );
}

type LeftoverSalesProps = {
  fund: FundDetails;
  audiences: NonNullable<FundDetails["audiences"]>;
  draft: number | undefined;
};

/** De cada R$ 100 da sobra, quanto cada público compra e por quê; sem comprador, a causa. */
function LeftoverSales({ fund, audiences, draft }: LeftoverSalesProps) {
  if (audiences.attracts.length === 0) {
    return (
      <NobodyBuys>
        A gestora não rende acima do CDI, e nenhum dos dois públicos compra cota nova de quem não rende mais que ele.
      </NobodyBuys>
    );
  }
  if (fund.investor_money && Number(fund.investor_money.free) <= 0) {
    const places = investedPlaces(fund.investor_money);
    return (
      <NobodyBuys>
        O dinheiro de quem aceita {RISK_TYPE_LABEL[fund.leverage.risk_type]} já está todo{" "}
        {places.shares ? `aplicado em ${places.names}` : "em cotas"}. Ele volta a ficar livre quando os investidores
        vendem {places.shares ? "cotas e ações" : "cotas"} e quando as gestoras pagam rendimentos.
      </NobodyBuys>
    );
  }

  const sales = leftoverPer100(audiences);
  const reasons = audienceReasons(audiences);
  return (
    <>
      <h3 className="text-sm font-semibold">
        {leftoverLead(audiences)}, eles compram até{" "}
        <span className="whitespace-nowrap">{displayMoneyWhole(sales.buys)}</span>
      </h3>
      <StackedBar
        size="xl"
        segments={[
          { key: "growth", fraction: sales.growth.buys / 100, fill: INVESTOR_MONEY_COLORS.growth },
          { key: "income", fraction: sales.income.buys / 100, fill: INVESTOR_MONEY_COLORS.income },
          { key: "unsold", fraction: sales.unsold / 100, fill: INVESTOR_MONEY_COLORS.refused },
        ]}
      />
      <div className="grid gap-2">
        {(["growth", "income"] as const).map((audience) => (
          <SalesLine
            key={audience}
            color={INVESTOR_MONEY_COLORS[audience]}
            label={AUDIENCE_LABELS[audience]}
            value={`${displayMoneyWhole(sales[audience].buys)} de ${displayMoneyWhole(sales[audience].of)}`}
            note={reasons[audience]}
          />
        ))}
        <SalesLine
          color={INVESTOR_MONEY_COLORS.refused}
          label="Fica sem comprador"
          value={displayMoneyWhole(sales.unsold)}
        />
      </div>
      {draft !== undefined && (
        <DistributionPreview fundId={fund.id} audiences={audiences} sales={sales} draft={draft} />
      )}
    </>
  );
}

function NobodyBuys({ children }: { children: ReactNode }) {
  return (
    <>
      <h3 className="text-sm font-semibold">Hoje ninguém compra a sobra de uma emissão</h3>
      <p className="text-[13px] text-muted-foreground">{children}</p>
    </>
  );
}

function SalesLine({ color, label, value, note }: { color: string; label: string; value: string; note?: string }) {
  return (
    <div className="flex items-start gap-2.25 text-[13px]">
      <span className="mt-1 size-2.5 shrink-0 rounded-[3px]" style={{ background: color }} />
      <span className="grid min-w-0 flex-1 gap-0.5">
        <span className="flex flex-wrap justify-between gap-x-3">
          <span>{label}</span>
          <span className="font-mono font-semibold whitespace-nowrap">{value}</span>
        </span>
        {note && <span className="text-xs text-muted-foreground">{note}</span>}
      </span>
    </div>
  );
}

type DistributionPreviewProps = {
  fundId: number;
  audiences: LeftoverSalesProps["audiences"];
  sales: ReturnType<typeof leftoverPer100>;
  draft: number;
};

/** O que muda na sobra com a parte distribuída que está na régua. */
function DistributionPreview({ fundId, audiences, sales, draft }: DistributionPreviewProps) {
  // A partida guiada só responde o que o roteiro gravou: ali o card mostra hoje
  const guided = useIsGuided();
  const points = draft !== rateToPoints(audiences.distribution_rate) && !guided ? draft : null;
  const { preview, refused, error, refetch, checking } = useFundAudiencesPreview(fundId, points);
  if (points === null) return null;

  if (error) {
    return <ErrorState title="Não deu para calcular a prévia" error={error} onRetry={() => void refetch()} />;
  }
  if (refused) return <p className="text-[13px] text-muted-foreground">{refused}</p>;
  if (!preview) return <Skeleton className="h-14" />;

  const next = leftoverPer100(preview);
  const [before, after] = [sales.growth.buys, next.growth.buys];
  const change =
    before === after
      ? `segue em ${displayMoneyWhole(after)}`
      : `${after < before ? "cai" : "sobe"} de ${displayMoneyWhole(before)} para ${displayMoneyWhole(after)}`;
  return (
    <div className={cn(checking && "opacity-55")}>
      <Alert variant="info">
        <AlertDescription>
          Distribuindo {points}% do lucro, eles comprariam até <b>{displayMoneyWhole(next.buys)}</b> de cada R$ 100:
          quem busca crescimento {change}. Quem busca renda só muda conforme saem os próximos rendimentos.
        </AlertDescription>
      </Alert>
    </div>
  );
}
