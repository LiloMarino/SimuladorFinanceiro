import { Pause } from "lucide-react";
import { useState } from "react";
import { FundSection } from "@/shared/components/fund-section";
import { InfoHint } from "@/shared/components/info-hint";
import { MetricHint } from "@/shared/components/metric-hint";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Table, TableBody, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { useSimulationState } from "@/shared/hooks/queries/useSimulationState";
import { capitalize } from "@/shared/lib/utils";
import { displayMonthName, displayPercent } from "@/shared/lib/utils/display";
import type { BankPanel, BankProduct } from "@/types";
import { useChangeBankPlan } from "../../hooks/mutations/useChangeBankPlan";
import { useBankMonths } from "../../hooks/queries/useBankMonths";
import { captureBody, captureDraft, captureReason, type CaptureDraft } from "../../lib/bank-capture";
import { averageLoanRate } from "../../lib/bank-credit";
import { windowed, type HistoryWindow } from "../../lib/bank-history";
import { holdNote } from "../../lib/bank-limit";
import { CDI_SHARE } from "../../lib/bank-metrics";
import { CaptureRow } from "../capture-row";
import { FlowChart, type MonthFlow } from "../flow-chart";
import { PauseButton } from "../pause-button";
import { SaveBar } from "../save-bar";
import { WindowToggle } from "../window-toggle";

/** O que entrou e saiu mês a mês, com o mês que corre em cor clara. */
function FlowCard({ panel }: { panel: BankPanel }) {
  const [range, setRange] = useState<HistoryWindow>("year");
  const { data: history } = useBankMonths(panel.id);
  const { data: simulation } = useSimulationState();
  const today = simulation?.current_date;

  const closed: MonthFlow[] = (history?.months ?? []).map((month) => ({
    month: month.month,
    raised: Number(month.raised),
    withdrawn: Number(month.withdrawn),
    open: false,
  }));
  const current: MonthFlow[] = today
    ? [
        {
          month: `${today.slice(0, 7)}-01`,
          raised: Number(panel.month.raised),
          withdrawn: Number(panel.month.withdrawn),
          open: true,
        },
      ]
    : [];

  return (
    <FundSection
      title={
        <span className="flex items-center gap-1">
          Entrou e saiu por mês
          <InfoHint label="O que o gráfico mostra">
            <p>O que entrou de quem aplicou e o que saiu de quem sacou ou recebeu no vencimento.</p>
          </InfoHint>
        </span>
      }
      action={<WindowToggle value={range} onChange={setRange} />}
    >
      <div className="grid gap-2">
        <FlowChart flows={windowed([...closed, ...current], range)} />
        <p className="text-xs text-muted-foreground">
          Em R$ mil.
          {today && ` ${capitalize(displayMonthName(today))} em cor clara: o mês ainda não fechou.`}
        </p>
      </div>
    </FundSection>
  );
}

type CaptureTabProps = {
  panel: BankPanel;
  /** Por que o dono não decide agora; nulo quando decide */
  frozenReason: string | null;
};

export function CaptureTab({ panel, frozenReason }: CaptureTabProps) {
  // Sem edição, os campos seguem o plano que chega do servidor; a edição fica até salvar
  const [edits, setEdits] = useState<CaptureDraft | null>(null);
  const [editing, setEditing] = useState<BankProduct | null>(null);
  const draft = edits ?? captureDraft(panel.plan);
  const change = useChangeBankPlan(panel.id, "capture");
  const average = averageLoanRate(panel.cells);

  return (
    <div className="grid gap-5 pt-3">
      {/* Aviso de pausa */}
      {panel.plan.capture_paused && (
        <Alert variant="info" tone="strong">
          <Pause />
          <AlertDescription>
            Captação pausada. Nenhum título novo é vendido; saques e vencimentos seguem.
          </AlertDescription>
        </Alert>
      )}

      <FundSection
        title="O que o banco vende para captar"
        action={
          <PauseButton
            bankId={panel.id}
            area="capture"
            paused={panel.plan.capture_paused}
            frozenReason={frozenReason}
          />
        }
        description={`Pagar mais traz mais dinheiro e encarece o banco.${
          average === null ? "" : ` O juro médio dos empréstimos hoje é ${displayPercent(average, 1)} ao ano.`
        }`}
      >
        <div className="grid gap-4">
          <Table density="compact">
            <TableHeader>
              <TableRow>
                <TableHead>Título</TableHead>
                <TableHead>À venda</TableHead>
                <TableHead>
                  <span className="inline-flex items-center gap-1">
                    Paga
                    <MetricHint metric={CDI_SHARE} />
                  </span>
                </TableHead>
                <TableHead>Limite por mês</TableHead>
                <TableHead numeric>Captado</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {panel.products.map((info) => {
                const value = draft[info.product];
                if (!value) return null;
                return (
                  <CaptureRow
                    key={info.product}
                    panel={panel}
                    info={info}
                    value={value}
                    disabled={frozenReason !== null}
                    editing={editing === info.product}
                    onEdit={() => setEditing(info.product)}
                    onChange={(next) => setEdits({ ...draft, [info.product]: next })}
                  />
                );
              })}
            </TableBody>
          </Table>

          {holdNote(panel).blocked && (
            <p className="text-[13px] text-destructive">Nada entra enquanto a Basileia estiver abaixo do mínimo.</p>
          )}
          <SaveBar
            label="Salvar captação"
            reason={frozenReason ?? captureReason(draft, panel.products)}
            pending={change.isPending}
            onSave={() => change.mutate(captureBody(draft), { onSuccess: () => setEdits(null) })}
          />
        </div>
      </FundSection>

      <FlowCard panel={panel} />
    </div>
  );
}
