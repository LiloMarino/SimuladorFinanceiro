import { CalendarClock } from "lucide-react";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { displayMoney, displayNumber } from "@/shared/lib/utils/display";
import type { CompanyPanel } from "@/types";
import { FactoriesCard } from "../factories-card";
import { PlanCard } from "../plan-card";

type OperationTabProps = {
  panel: CompanyPanel;
  /** Por que o dono não decide agora; nulo quando decide */
  lockReason: string | null;
};

/** O que o dono decide: o plano do mês seguinte e as fábricas. */
export function OperationTab({ panel, lockReason }: OperationTabProps) {
  const next = panel.next_plan;

  return (
    <div className="grid gap-5 pt-3">
      {/* O plano que já está marcado para o mês seguinte */}
      {next && (
        <Alert variant="company">
          <CalendarClock />
          <AlertDescription>
            <b className="font-semibold">Mudança marcada para o mês seguinte.</b> Este mês segue com preço de{" "}
            {displayMoney(panel.plan.price)} e {displayNumber(panel.plan.production, 0)} unidades; no próximo, passa a{" "}
            {displayMoney(next.price)} e {displayNumber(next.production, 0)} unidades.
          </AlertDescription>
        </Alert>
      )}

      <PlanCard panel={panel} lockReason={lockReason} />
      <FactoriesCard panel={panel} lockReason={lockReason} />
    </div>
  );
}
