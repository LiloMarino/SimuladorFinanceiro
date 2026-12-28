import { useState } from "react";
import { FundSection } from "@/shared/components/fund-section";
import { InfoHint } from "@/shared/components/info-hint";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricHint } from "@/shared/components/metric-hint";
import { Slider } from "@/shared/components/ui/slider";
import { displayMoney, displayMonthName, displayPercent } from "@/shared/lib/utils/display";
import type { BankHistory, BankPanel } from "@/types";
import { useChangeBankPlan } from "../hooks/mutations/useChangeBankPlan";
import { dividendYield } from "../lib/bank-history";
import { PAYOUT } from "../lib/bank-metrics";
import { netMonthProfit } from "../lib/bank-month";
import { SaveBar } from "./save-bar";

const perShare = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
  minimumFractionDigits: 3,
  maximumFractionDigits: 3,
});

type PayoutCardProps = {
  panel: BankPanel;
  months: BankHistory["months"];
  /** Por que o dono não decide agora; nulo quando decide */
  frozenReason: string | null;
};

/** Quanto do lucro do mês vira dividendo, simulado sobre o último mês fechado. */
export function PayoutCard({ panel, months, frozenReason }: PayoutCardProps) {
  // Sem edição, a barra segue o plano que chega do servidor; a edição fica até salvar
  const [edit, setEdit] = useState<number | null>(null);
  const points = edit ?? Math.round(Number(panel.plan.payout) * 100);
  const change = useChangeBankPlan(panel.id, "payout");
  const last = months.at(-1);
  const profit = last ? Number(last.profit) : netMonthProfit(panel);
  const paid = (Math.max(profit, 0) * points) / 100;
  const quotas = Number(panel.quotas);
  const yearYield = dividendYield(months, panel.price, panel.quotas);

  return (
    <FundSection
      title={
        <span className="flex items-center gap-1">
          {PAYOUT.label}
          <MetricHint metric={PAYOUT} />
        </span>
      }
    >
      <div className="grid gap-3">
        <div className="flex items-baseline justify-between gap-3">
          <b className="font-mono text-[28px] font-semibold">{points}%</b>
          <span className="text-[13px] text-muted-foreground">{100 - points}% fica no banco</span>
        </div>
        <Slider
          aria-label={PAYOUT.label}
          value={points}
          onValueChange={setEdit}
          min={0}
          max={100}
          step={5}
          disabled={frozenReason !== null}
        />
        <div>
          <KeyValueRow
            label={last ? `Com o lucro de ${displayMonthName(last.month)}` : "Com o lucro deste mês até agora"}
            value={displayMoney(paid)}
          />
          <KeyValueRow label="Por ação" value={quotas > 0 ? perShare.format(paid / quotas) : "—"} />
          <KeyValueRow
            label={
              <span className="inline-flex items-center gap-1">
                Dividend yield em 12 meses
                <InfoHint label="O que é dividend yield">
                  <p>
                    Os dividendos dos últimos 12 meses divididos pelo valor do banco na bolsa. R$ 6 de dividendos por
                    uma ação de R$ 100 dão 6%. Só existe com a ação na bolsa.
                  </p>
                </InfoHint>
              </span>
            }
            value={yearYield === null ? "—" : displayPercent(yearYield, 1)}
          />
        </div>
        <SaveBar
          stacked
          label={`Salvar ${points}%`}
          reason={frozenReason}
          pending={change.isPending}
          onSave={() => change.mutate({ payout: (points / 100).toFixed(4) }, { onSuccess: () => setEdit(null) })}
        />
      </div>
    </FundSection>
  );
}
