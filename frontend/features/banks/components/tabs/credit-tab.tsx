import { useState } from "react";
import { MetricHint } from "@/shared/components/metric-hint";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import type { BankPanel } from "@/types";
import { useChangeBankPlan } from "../../hooks/mutations/useChangeBankPlan";
import { LINE_LABEL } from "../../lib/bank-labels";
import { CASH_RESERVE, TARGET_BASEL } from "../../lib/bank-metrics";
import { creditBody, creditDraft, creditReason, type CreditDraft } from "../../lib/bank-credit";
import { CreditTable } from "../credit-table";
import { PercentField } from "../percent-field";
import { PlayerLendingCard } from "../player-lending-card";
import { SaveBar } from "../save-bar";
import { SplitFields } from "../split-fields";

type CreditTabProps = {
  panel: BankPanel;
  /** Por que o dono não decide agora; nulo quando decide */
  frozenReason: string | null;
};

export function CreditTab({ panel, frozenReason }: CreditTabProps) {
  // Sem edição, os campos seguem o plano que chega do servidor; a edição fica até salvar
  const [edits, setEdits] = useState<CreditDraft | null>(null);
  const draft = edits ?? creditDraft(panel.plan);
  const change = useChangeBankPlan(panel.id, "credit");
  const disabled = frozenReason !== null;
  const reason = frozenReason ?? creditReason(draft, panel.minimum_basel);
  const edit = (patch: Partial<CreditDraft>) => setEdits({ ...draft, ...patch });

  return (
    <div className="grid gap-5 pt-3">
      <Card>
        <CardHeader>
          <CardTitle>Para quem emprestar o dinheiro novo</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid gap-5">
            <SplitFields
              id="bank-grades"
              title="Por nota do tomador (AAA paga menos juro e dá menos calote)"
              name="por nota"
              split={draft.grades}
              disabled={disabled}
              onChange={(grades) => edit({ grades })}
              className="grid grid-cols-4 gap-3 xl:grid-cols-7"
            />
            <SplitFields
              id="bank-lines"
              title="Por linha de crédito"
              name="por linha"
              split={draft.lines}
              labels={LINE_LABEL}
              disabled={disabled}
              onChange={(lines) => edit({ lines })}
              className="grid max-w-xl grid-cols-3 gap-3"
            />
            <div className="grid max-w-xl grid-cols-2 items-start gap-3">
              <PercentField
                id="bank-target-basel"
                label={
                  <span className="inline-flex items-center gap-1">
                    {TARGET_BASEL.label}
                    <MetricHint metric={TARGET_BASEL} />
                  </span>
                }
                value={draft.targetBasel}
                disabled={disabled}
                note="até onde o banco empresta"
                onChange={(targetBasel) => edit({ targetBasel })}
              />
              <PercentField
                id="bank-cash-reserve"
                label={
                  <span className="inline-flex items-center gap-1">
                    {CASH_RESERVE.label}
                    <MetricHint metric={CASH_RESERVE} />
                  </span>
                }
                value={draft.cashReserve}
                disabled={disabled}
                note="do CDB de liquidez diária"
                onChange={(cashReserve) => edit({ cashReserve })}
              />
            </div>
            <SaveBar
              label="Salvar crédito"
              reason={reason}
              pending={change.isPending}
              onSave={() => change.mutate(creditBody(draft), { onSuccess: () => setEdits(null) })}
            />
          </div>
        </CardContent>
      </Card>

      <PlayerLendingCard panel={panel} frozenReason={frozenReason} />

      <CreditTable panel={panel} />
    </div>
  );
}
