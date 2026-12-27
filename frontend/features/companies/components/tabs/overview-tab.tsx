import { useState } from "react";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { InfoHint } from "@/shared/components/info-hint";
import { Kpi } from "@/shared/components/kpi";
import { MetricLabel } from "@/shared/components/metric-hint";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { displayMoney, displayNumber, displayResult } from "@/shared/lib/utils/display";
import type { CompanyPanel } from "@/types";
import { SALES_LIMIT } from "../../lib/company-labels";
import { MARKET_SHARE, MONTHS_OF_CASH, QUALITY } from "../../lib/company-metrics";
import { profitCashGap } from "../../lib/company-month";
import { BalanceCard } from "../balance-card";
import { ContributeDialog } from "../contribute-dialog";
import { SectorCard } from "../sector-card";

const CELL = "px-4 py-3.5 nth-[2n]:border-l xl:not-first:border-l";

type OverviewTabProps = {
  panel: CompanyPanel;
  /** Por que o dono não decide agora; nulo quando decide */
  lockReason: string | null;
};

/** Por que o lucro e o caixa do mês não são o mesmo número. */
function ProfitCashHint() {
  return (
    <InfoHint label="Por que o lucro e o caixa são diferentes">
      <div className="space-y-1 text-left">
        <p>
          O lucro conta só o custo do que foi vendido. O que a fábrica produziu e ficou parado no estoque já saiu do
          caixa, mas ainda não entrou no custo.
        </p>
        <p>
          O desgaste da fábrica é o contrário: entra no custo todo mês sem tirar dinheiro do caixa, porque a fábrica já
          foi paga quando abriu.
        </p>
        <p>
          Ex.: lucro de R$ 9.900 com 100 unidades a R$ 65 indo para o estoque e R$ 5.000 de desgaste: o caixa sobe R$
          8.400.
        </p>
      </div>
    </InfoHint>
  );
}

export function OverviewTab({ panel, lockReason }: OverviewTabProps) {
  const [contributing, setContributing] = useState(false);
  const month = panel.last_month;
  const profit = month === null ? null : Number(month.profit);
  const gap = month === null ? null : profitCashGap(month);
  const limit = month === null ? null : SALES_LIMIT[month.limit];

  return (
    <div className="grid gap-5 pt-3">
      {/* Os números do último mês */}
      <Card size="flush">
        <div className="grid grid-cols-2 xl:grid-cols-4">
          <Kpi
            className={CELL}
            label={
              <span className="inline-flex items-center gap-1">
                Lucro do último mês
                <ProfitCashHint />
              </span>
            }
            value={profit === null ? "—" : displayResult(profit)}
            tone={profit === null ? "default" : profit > 0 ? "success" : profit < 0 ? "destructive" : "default"}
            note={month === null ? "nenhum mês fechado ainda" : "já sem o imposto"}
          />
          <Kpi
            className={CELL}
            label="Caixa"
            value={displayMoney(panel.balance.cash)}
            note={
              month === null
                ? "o que a empresa tem para comprar material e pagar a folha"
                : `${displayResult(month.cash_change)} no último mês`
            }
          />
          <Kpi
            className={CELL}
            label="Estoque"
            value={`${displayNumber(panel.balance.stock_units, 0)} un.`}
            note={`${displayMoney(panel.balance.stock_value)} pelo custo médio`}
          />
          <Kpi
            className={CELL}
            label={<MetricLabel metric={MARKET_SHARE} />}
            value={MARKET_SHARE.format(panel.market_share)}
            note={`qualidade ${QUALITY.format(panel.quality)}, com 1 na média do setor`}
          />
        </div>
      </Card>

      <div className="grid items-start gap-5 xl:grid-cols-2">
        <div className="grid gap-5">
          {/* O que segura a venda */}
          <Card variant={month?.limit === "CASH" ? "destructive-soft" : "default"}>
            <CardHeader>
              <CardTitle>O que segurou a venda no último mês</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid justify-items-start gap-3">
                <p className="text-[13px]">
                  {limit === null ? (
                    "A empresa ainda não fechou um mês. No fim deste, aqui aparece o que segurou a venda: a procura, a fábrica ou o caixa."
                  ) : (
                    <>
                      <b className="font-semibold">{limit.title}</b> {limit.action}
                    </>
                  )}
                </p>
                {gap && <p className="text-[13px] text-muted-foreground">{gap}</p>}
                <div className="flex flex-wrap items-center gap-3">
                  <DisabledHint reason={lockReason}>
                    <Button variant="company" disabled={lockReason !== null} onClick={() => setContributing(true)}>
                      Aportar dinheiro
                    </Button>
                  </DisabledHint>
                  {panel.months_of_cash !== null && (
                    <span className="inline-flex items-center gap-1.5 text-xs text-muted-foreground">
                      <MetricLabel metric={MONTHS_OF_CASH} />
                      <b className="font-mono font-semibold text-foreground">
                        {MONTHS_OF_CASH.format(panel.months_of_cash)}
                      </b>
                    </span>
                  )}
                </div>
              </div>
            </CardContent>
          </Card>

          <BalanceCard panel={panel} />
        </div>

        <SectorCard sector={panel.sector_info} />
      </div>

      <ContributeDialog
        open={contributing}
        onOpenChange={setContributing}
        companyId={panel.company_id}
        companyName={panel.name}
      />
    </div>
  );
}
