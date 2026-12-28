import { ArrowRight } from "lucide-react";
import { Button } from "@/shared/components/ui/button";
import { Card, CardAction, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { CreditGradeMark } from "@/shared/components/credit-grade-mark";
import { Kpi } from "@/shared/components/kpi";
import { MetricHint, MetricLabel } from "@/shared/components/metric-hint";
import { isDowngrade } from "@/shared/lib/credit";
import { CREDIT_GRADE, CURVE_VALUE, DAY_PRICE } from "@/shared/lib/debenture-metrics";
import { cn } from "@/shared/lib/utils";
import { displayIsoDate, displayMoney } from "@/shared/lib/utils/display";
import { displayGain } from "@/features/treasury/lib/treasury";
import type { DebentureHolding } from "@/types";
import { debentureRateLabel, markOf } from "../lib/debentures";

const sum = (holdings: DebentureHolding[], field: "invested" | "curve_value" | "market_value") =>
  holdings.reduce((total, holding) => total + Number(holding[field]), 0);

const markTone = (value: number) => (value > 0 ? "success" : value < 0 ? "destructive" : undefined);

type DebentureHoldingsCardProps = {
  holdings: DebentureHolding[];
  onSell: (holding: DebentureHolding) => void;
};

/** As debêntures da carteira: a nota da compra e a de hoje, o que rendem até o fim e o que valem se vendidas hoje. */
export function DebentureHoldingsCard({ holdings, onSell }: DebentureHoldingsCardProps) {
  const curve = sum(holdings, "curve_value");
  const market = sum(holdings, "market_value");

  return (
    <Card className="overflow-hidden">
      <CardHeader>
        <CardTitle>Suas debêntures</CardTitle>
        <CardDescription>
          Levada até o vencimento, a debênture paga a curva se a empresa honrar. Dá para vender em qualquer dia pelo
          preço do dia, que cai quando a nota piora.
        </CardDescription>
        <CardAction>
          <div className="flex gap-6">
            <Kpi size="sm" label="Aplicado" value={displayMoney(sum(holdings, "invested"))} />
            <Kpi
              size="sm"
              label={
                <>
                  Na curva <MetricHint metric={CURVE_VALUE} />
                </>
              }
              value={displayMoney(curve)}
            />
            <Kpi
              size="sm"
              label={
                <>
                  Preço do dia <MetricHint metric={DAY_PRICE} />
                </>
              }
              value={displayMoney(market)}
              tone={markTone(market - curve)}
            />
          </div>
        </CardAction>
      </CardHeader>

      <Table density="compact">
        <TableHeader>
          <TableRow>
            <TableHead>Título</TableHead>
            <TableHead>
              <MetricLabel metric={CREDIT_GRADE} />
            </TableHead>
            <TableHead numeric>Aplicado</TableHead>
            <TableHead numeric>
              <MetricLabel metric={CURVE_VALUE} />
            </TableHead>
            <TableHead numeric>
              <MetricLabel metric={DAY_PRICE} />
            </TableHead>
            <TableHead numeric>Vendendo hoje</TableHead>
            <TableHead>
              <span className="sr-only">Vender</span>
            </TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {holdings.map((holding) => (
            <HoldingRow key={holding.asset_uuid} holding={holding} onSell={() => onSell(holding)} />
          ))}
        </TableBody>
      </Table>
    </Card>
  );
}

function HoldingRow({ holding, onSell }: { holding: DebentureHolding; onSell: () => void }) {
  const mark = markOf(holding);
  const fell = isDowngrade(holding.grade_at_purchase, holding.grade);

  return (
    <TableRow>
      <TableCell>
        <div className="grid gap-0.5">
          <span className="font-medium">{holding.name}</span>
          <span className="text-xs text-muted-foreground">
            {debentureRateLabel(holding.rate_index, holding.spread)} · vence em {displayIsoDate(holding.maturity_date)}
          </span>
        </div>
      </TableCell>
      <TableCell>
        <GradeChange before={holding.grade_at_purchase} now={holding.grade} fell={fell} />
      </TableCell>
      <TableCell numeric>{displayMoney(holding.invested)}</TableCell>
      <TableCell numeric>{displayMoney(holding.curve_value)}</TableCell>
      <TableCell numeric>
        <div className="grid justify-items-end">
          <span>{displayMoney(holding.market_value)}</span>
          {mark !== 0 && (
            <span className={cn("text-xs", mark < 0 ? "text-destructive" : "text-success")}>
              {displayGain(mark)} ante a curva
            </span>
          )}
        </div>
      </TableCell>
      <TableCell numeric>
        <span className="font-medium">{displayMoney(holding.net_sale_value)}</span>
      </TableCell>
      <TableCell className="text-right">
        <Button variant="outline" size="sm" onClick={onSell}>
          Vender
        </Button>
      </TableCell>
    </TableRow>
  );
}

/** A nota da compra e a de hoje lado a lado; igual, só a de hoje. */
function GradeChange({
  before,
  now,
  fell,
}: {
  before: DebentureHolding["grade"];
  now: DebentureHolding["grade"];
  fell: boolean;
}) {
  if (before === now) return <CreditGradeMark grade={now} size="sm" />;
  return (
    <span
      className="inline-flex items-center gap-1"
      aria-label={`Nota ${before} na compra, ${now} hoje`}
      title={fell ? "A nota caiu desde a compra" : "A nota subiu desde a compra"}
    >
      <CreditGradeMark grade={before} size="sm" />
      <ArrowRight className={cn("size-3.5", fell ? "text-destructive" : "text-success")} aria-hidden />
      <CreditGradeMark grade={now} size="sm" />
    </span>
  );
}
