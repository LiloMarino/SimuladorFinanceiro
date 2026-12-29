import { KeyValueRow } from "@/shared/components/key-value-row";
import { Badge } from "@/shared/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { displayMoney, displayMonthNameYear, displayNumber, displayResult } from "@/shared/lib/utils/display";
import type { CompanyMonth, CompanyPanel } from "@/types";
import { BalanceCard } from "../balance-card";
import { ClosedMonthsCard } from "../closed-months-card";
import { SALES_LIMIT, SALES_LIMIT_SHORT } from "../../lib/company-labels";
import { MARKET_SHARE } from "../../lib/company-metrics";
import { monthLines, profitCashGap } from "../../lib/company-month";

/** A conta de um mês fechado, da receita ao lucro. */
function MonthStatement({ month }: { month: CompanyMonth }) {
  const gap = profitCashGap(month);

  return (
    <Card>
      <CardHeader>
        <CardTitle>A conta de {displayMonthNameYear(month.month)}</CardTitle>
      </CardHeader>
      <CardContent>
        {monthLines(month).map((line) => (
          <KeyValueRow key={line.label} label={line.label} value={displayResult(line.value)} />
        ))}
        <KeyValueRow label="Lucro do mês" value={displayResult(month.profit)} total />
        <div className="mt-3">
          <KeyValueRow label="O caixa mudou" value={displayResult(month.cash_change)} />
          {gap && <p className="pt-1 text-xs text-muted-foreground">{gap}</p>}
        </div>
      </CardContent>
    </Card>
  );
}

/** Produção e venda do mês: o que saiu da fábrica, o que foi vendido e o custo de cada unidade. */
function MonthUnits({ month }: { month: CompanyMonth }) {
  const limit = SALES_LIMIT[month.limit];

  return (
    <Card variant={month.limit === "CASH" ? "destructive-soft" : "default"}>
      <CardHeader>
        <CardTitle>Produção e venda</CardTitle>
      </CardHeader>
      <CardContent>
        <KeyValueRow label="Produzido" value={`${displayNumber(month.produced, 0)} un.`} />
        <KeyValueRow label="Vendido" value={`${displayNumber(month.sold, 0)} un.`} />
        <KeyValueRow label="No estoque no fim do mês" value={`${displayNumber(month.stock_units, 0)} un.`} />
        <KeyValueRow label="Preço de venda" value={displayMoney(month.price)} />
        <KeyValueRow label="Material de uma unidade" value={displayMoney(month.material_cost_per_unit)} />
        <KeyValueRow label={MARKET_SHARE.label} value={MARKET_SHARE.format(month.market_share)} />
        <KeyValueRow
          label="O que segurou a venda"
          value={
            <Badge variant="secondary" size="sm">
              {SALES_LIMIT_SHORT[month.limit]}
            </Badge>
          }
          valueClassName=""
        />
        <p className="pt-2 text-[13px] text-muted-foreground">
          <b className="font-semibold text-foreground">{limit.title}</b> {limit.action}
        </p>
      </CardContent>
    </Card>
  );
}

/** A conta do último mês, o balanço de hoje e o histórico. */
export function ResultTab({ panel }: { panel: CompanyPanel }) {
  const last = panel.last_month;

  return (
    <div className="grid grid-cols-1 gap-5 pt-3">
      <div className="grid items-start gap-5 xl:grid-cols-3">
        {last === null ? (
          <Card className="xl:col-span-2">
            <CardContent>
              <p className="text-[13px] text-muted-foreground">
                A empresa ainda não fechou um mês. Na virada, a conta dele aparece aqui, linha a linha, da receita ao
                lucro, com o que segurou a venda.
              </p>
            </CardContent>
          </Card>
        ) : (
          <>
            <MonthStatement month={last} />
            <MonthUnits month={last} />
          </>
        )}
        <BalanceCard panel={panel} />
      </div>

      <ClosedMonthsCard companyId={panel.company_id} />
    </div>
  );
}
