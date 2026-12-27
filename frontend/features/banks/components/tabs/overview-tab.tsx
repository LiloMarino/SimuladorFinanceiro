import { useState } from "react";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { Kpi } from "@/shared/components/kpi";
import { MetricHint, MetricLabel } from "@/shared/components/metric-hint";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { BASEL } from "@/shared/lib/bank-metrics";
import { displayMoney, displayResult, displaySignedMoney } from "@/shared/lib/utils/display";
import type { BankPanel } from "@/types";
import { lendingStatus } from "../../lib/bank-limit";
import { RISK_WEIGHT, TARGET_BASEL } from "../../lib/bank-metrics";
import { netMonthProfit } from "../../lib/bank-month";
import { BalanceSheet } from "../balance-sheet";
import { BaselRuler } from "../basel-ruler";
import { ContributeDialog } from "../contribute-dialog";

const CELL = "px-4 py-3.5 nth-[2n]:border-l xl:not-first:border-l";

type OverviewTabProps = {
  panel: BankPanel;
  /** Por que o dono não decide agora; nulo quando decide */
  frozenReason: string | null;
};

export function OverviewTab({ panel, frozenReason }: OverviewTabProps) {
  const [contributing, setContributing] = useState(false);
  const status = lendingStatus(panel);
  const profit = netMonthProfit(panel);
  const basel = panel.basel === null ? null : Number(panel.basel);
  const minimum = Number(panel.minimum_basel);
  const target = Number(panel.plan.target_basel);

  return (
    <div className="grid gap-5 pt-3">
      {/* Os números de hoje */}
      <Card size="flush">
        <div className="grid grid-cols-2 xl:grid-cols-4">
          <Kpi
            className={CELL}
            label="Patrimônio"
            value={displaySignedMoney(panel.equity)}
            note="o que o banco tem menos o que deve"
          />
          <Kpi
            className={CELL}
            label={<MetricLabel metric={BASEL} />}
            value={basel === null ? "—" : BASEL.format(basel)}
            tone={status.blocked ? "destructive" : "default"}
            note={basel === null ? "sem crédito dado" : "dinheiro próprio para cada R$ 100 emprestados"}
          />
          <Kpi
            className={CELL}
            label="Caixa"
            value={displayMoney(panel.cash)}
            note={`${displayMoney(panel.reserved_cash)} guardados para saques e contas do mês`}
          />
          <Kpi
            className={CELL}
            label="Lucro do mês até agora"
            value={displayResult(profit)}
            tone={profit > 0 ? "success" : profit < 0 ? "destructive" : "default"}
            note="já sem o imposto"
          />
        </div>
      </Card>

      <div className="grid items-start gap-5 xl:grid-cols-2">
        <BalanceSheet panel={panel} />

        <div className="grid gap-5">
          {/* O que segura o crédito */}
          <Card variant={status.blocked ? "destructive-soft" : "default"}>
            <CardHeader>
              <CardTitle>O que segura o crédito hoje</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid justify-items-start gap-3">
                <p className="text-[13px]">
                  <b className="font-semibold">{status.title}</b> {status.action}
                </p>
                <DisabledHint reason={frozenReason}>
                  <Button variant="bank" disabled={frozenReason !== null} onClick={() => setContributing(true)}>
                    Aportar dinheiro
                  </Button>
                </DisabledHint>
              </div>
            </CardContent>
          </Card>

          {/* Régua da Basileia */}
          <Card>
            <CardHeader>
              <CardTitle>
                <span className="flex items-center gap-1">
                  Basileia contra o mínimo e o alvo
                  <MetricHint metric={TARGET_BASEL} />
                </span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid gap-3">
                <BaselRuler basel={basel} critical={Number(panel.critical_basel)} minimum={minimum} target={target} />
                <p className="text-[13px] text-muted-foreground">
                  Na conta, o crédito vale {displayMoney(panel.risk_assets)} depois do peso do risco{" "}
                  <MetricHint metric={RISK_WEIGHT} />.
                  {Number(panel.equity_above_minimum) > 0 &&
                    ` O patrimônio pode cair ${displayMoney(panel.equity_above_minimum)} antes de o banco travar.`}
                </p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      <ContributeDialog open={contributing} onOpenChange={setContributing} bankId={panel.id} bankName={panel.name} />
    </div>
  );
}
