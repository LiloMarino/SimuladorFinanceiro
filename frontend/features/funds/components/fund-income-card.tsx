import { CalendarClock, Pencil, TriangleAlert } from "lucide-react";
import { FundSection } from "@/shared/components/fund-section";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricHint } from "@/shared/components/metric-hint";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { DISTRIBUTION_RATE, YIELD_PER_QUOTA } from "@/shared/lib/fund-metrics";
import { fundStage } from "@/shared/lib/fund-view";
import {
  displayDayMonth,
  displayIsoDate,
  displayMoney,
  displayMonthName,
  displayPercent,
} from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";
import type { FundTabActions } from "../lib/fund-tabs";

type FundIncomeCardProps = { fund: FundDetails; actions: Pick<FundTabActions, "open"> };

/** O rendimento do mês em curso: o previsto por cota, a parte distribuída, a data-com e o pagamento. */
export function FundIncomeCard({ fund, actions }: FundIncomeCardProps) {
  const plan = fund.distribution;
  const stage = fundStage(fund);
  const title = `Rendimento de ${displayMonthName(plan.cum_date_on)}`;

  if (stage === "closed") {
    return (
      <FundSection title={title}>
        <p className="text-[13px] text-muted-foreground">Começa a contar depois da oferta pública.</p>
      </FundSection>
    );
  }

  return (
    <FundSection
      title={title}
      action={
        fund.my_role === "manager" && (
          <Button size="xs" variant="outline" onClick={() => actions.open("distribution")}>
            <Pencil />
            Mudar parte
          </Button>
        )
      }
    >
      <div className="grid gap-3">
        <div>
          <KeyValueRow
            label={
              <span className="inline-flex items-center gap-1">
                Previsto por cota
                <MetricHint metric={YIELD_PER_QUOTA} />
              </span>
            }
            value={stage === "offer" ? "—" : displayMoney(plan.projected_per_quota)}
            note={stage === "offer" ? "sai com o primeiro mês" : "pelo lucro até hoje"}
          />
          <KeyValueRow
            label={
              <span className="inline-flex items-center gap-1">
                Vira rendimento
                <MetricHint metric={DISTRIBUTION_RATE} />
              </span>
            }
            value={displayPercent(plan.rate, 0)}
            note="do lucro do mês"
          />
          <KeyValueRow label={`Quem tem cota em ${displayDayMonth(plan.cum_date_on)}`} value="recebe" />
          <KeyValueRow label="Pagamento" value={displayDayMonth(plan.pay_on)} />
        </div>
        {!plan.cash_enough && (
          <Alert variant="warning">
            <TriangleAlert />
            <AlertDescription>
              O caixa de {displayMoney(plan.cash)} não cobre os {displayMoney(plan.projected)} do mês: cada cota
              receberia só o que o caixa dividido pelas cotas der.
            </AlertDescription>
          </Alert>
        )}
        {plan.pending_rate !== null && plan.pending_from && (
          <Alert variant="info">
            <CalendarClock />
            <AlertDescription>
              A parte nova de {displayPercent(plan.pending_rate, 0)} vale a partir de{" "}
              {displayIsoDate(plan.pending_from)}.
            </AlertDescription>
          </Alert>
        )}
      </div>
    </FundSection>
  );
}
