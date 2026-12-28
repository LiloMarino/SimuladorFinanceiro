import { Pause } from "lucide-react";
import { useState } from "react";
import { FundSection } from "@/shared/components/fund-section";
import { InfoHint } from "@/shared/components/info-hint";
import { Kpi } from "@/shared/components/kpi";
import { MetricHint } from "@/shared/components/metric-hint";
import { QuantityStepper } from "@/shared/components/quantity-stepper";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableEmptyRow,
  TableHead,
  TableHeader,
  TableRow,
} from "@/shared/components/ui/table";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { BankPanel } from "@/types";
import { useChangeBankPlan } from "../../hooks/mutations/useChangeBankPlan";
import {
  CREDIT_PRESETS,
  creditBody,
  creditDraft,
  creditEffect,
  creditReason,
  demandAt,
  percentOf,
  presetGrades,
  presetOf,
  splitGap,
  type CreditDraft,
  type CreditPreset,
} from "../../lib/bank-credit";
import { adjustmentText, BASEL_ZONES, CASH_ZONES, PRICE_ZONES } from "../../lib/bank-dials";
import { LINE_LABEL } from "../../lib/bank-labels";
import { CASH_RESERVE, TARGET_BASEL } from "../../lib/bank-metrics";
import { CreditTable } from "../credit-table";
import { PauseButton } from "../pause-button";
import { RiskDial } from "../risk-dial";
import { SaveBar } from "../save-bar";

const LINES = ["PERSONAL", "MORTGAGE", "RURAL"] as const satisfies readonly BankPanel["cells"][number]["line"][];

const DEBTOR_STATE = {
  ok: { label: "Em dia", variant: "success" },
  late: { label: "Atrasado", variant: "warning" },
  lost: { label: "Calote", variant: "destructive" },
} as const;

const debtorState = (debtor: BankPanel["debtors"][number]) => {
  if (debtor.written_off) return DEBTOR_STATE.lost;
  return debtor.days_late > 0 ? DEBTOR_STATE.late : DEBTOR_STATE.ok;
};

/** Quanto falta ou passa de 100% numa divisão. */
function SplitStatus({ gap }: { gap: number }) {
  return (
    <span role="status" className={cn("text-[13px] font-medium", gap === 0 ? "text-success" : "text-warning")}>
      {gap === 0
        ? "Tudo repartido"
        : `${gap > 0 ? "Falta repartir" : "Passou"} ${Math.abs(gap).toLocaleString("pt-BR")}%`}
    </span>
  );
}

/** Quem joga e as gestoras que devem ao banco. */
function Debtors({ debtors }: { debtors: BankPanel["debtors"] }) {
  return (
    <FundSection
      title="Quem da sala deve ao banco"
      description="Jogadores e gestoras entram como o público: cada um na sua nota, na linha Pessoal."
    >
      <Table density="compact">
        <TableHeader>
          <TableRow>
            <TableHead>Quem</TableHead>
            <TableHead numeric>Deve</TableHead>
            <TableHead numeric>Juro ao ano</TableHead>
            <TableHead>Situação</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {debtors.length === 0 && <TableEmptyRow colSpan={4}>Ninguém ainda.</TableEmptyRow>}
          {debtors.map((debtor) => {
            const state = debtorState(debtor);
            return (
              <TableRow key={debtor.loan_id}>
                <TableCell>{debtor.name}</TableCell>
                <TableCell numeric>{displayMoney(debtor.balance)}</TableCell>
                <TableCell numeric>{displayPercent(debtor.annual_rate, 1)}</TableCell>
                <TableCell>
                  <Badge variant={state.variant} size="tag">
                    {state.label}
                  </Badge>
                </TableCell>
              </TableRow>
            );
          })}
        </TableBody>
      </Table>
    </FundSection>
  );
}

/** Juro, calote e sobra de um ano para a divisão escolhida. */
function Expectation({ effect }: { effect: ReturnType<typeof creditEffect> }) {
  const percent = (value: number | undefined) => (value === undefined ? "—" : displayPercent(value, 1));

  return (
    <FundSection title="O que esperar" description="Por ano, para cada R$ 100 emprestados nesta divisão.">
      <div className="grid grid-cols-2 gap-3 rounded-lg bg-subtle px-4 py-3">
        <Kpi size="sm" label="Juro que entra" value={percent(effect?.interest)} />
        <Kpi size="sm" label="Calote esperado" value={percent(effect?.losses)} />
        <Kpi
          size="sm"
          label="Sobra por ano"
          value={percent(effect?.net)}
          tone={effect === null ? "default" : effect.net < 0 ? "destructive" : "success"}
        />
      </div>
    </FundSection>
  );
}

type CreditTabProps = {
  panel: BankPanel;
  /** Por que o dono não decide agora; nulo quando decide */
  frozenReason: string | null;
};

export function CreditTab({ panel, frozenReason }: CreditTabProps) {
  // Sem edição, os campos seguem o plano que chega do servidor; a edição fica até salvar
  const [edits, setEdits] = useState<CreditDraft | null>(null);
  const [line, setLine] = useState<(typeof LINES)[number]>("PERSONAL");
  const draft = edits ?? creditDraft(panel.plan);
  const change = useChangeBankPlan(panel.id, "credit");
  const disabled = frozenReason !== null;
  const reason = frozenReason ?? creditReason(draft, panel.minimum_basel);
  const edit = (patch: Partial<CreditDraft>) => setEdits({ ...draft, ...patch });

  const demand = demandAt(panel.credit_prices, draft.adjustment);
  const askers = Math.round(demand * 100);
  const target = percentOf(draft.targetBasel);
  const cash = percentOf(draft.cashReserve);
  const minimum = Number(panel.minimum_basel) * 100;

  return (
    <div className="grid items-start gap-5 pt-3 xl:grid-cols-[minmax(0,1fr)_300px] 2xl:grid-cols-[minmax(0,1fr)_340px]">
      {/* Aviso de pausa */}
      {panel.plan.credit_paused && (
        <Alert variant="info" tone="strong" className="xl:col-span-2">
          <Pause />
          <AlertDescription>
            Crédito pausado. Nenhum empréstimo novo sai; os que estão em aberto seguem até vencer, e o caixa e a
            Basileia sobem.
          </AlertDescription>
        </Alert>
      )}

      <div className="grid min-w-0 gap-5">
        <FundSection
          title="Para quem emprestar"
          description="Aumente quem você quer atender. Nota sem nada fica sem crédito no seu banco, inclusive quem joga."
          action={
            <PauseButton
              bankId={panel.id}
              area="credit"
              paused={panel.plan.credit_paused}
              frozenReason={frozenReason}
            />
          }
        >
          <div className="grid gap-4">
            {/* Perfis prontos */}
            <ToggleGroup
              variant="segmented"
              aria-label="Perfil de crédito"
              disabled={disabled}
              value={[presetOf(draft.grades) ?? "custom"]}
              onValueChange={(values) => {
                const preset = values[0] as CreditPreset | "custom" | undefined;
                if (preset && preset !== "custom") edit({ grades: presetGrades(preset) });
              }}
            >
              {Object.entries(CREDIT_PRESETS).map(([key, preset]) => (
                <ToggleGroupItem key={key} value={key}>
                  {preset.label}
                </ToggleGroupItem>
              ))}
              <ToggleGroupItem value="custom">Do seu jeito</ToggleGroupItem>
            </ToggleGroup>

            {/* Linhas de crédito */}
            <div className="grid gap-2">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="text-[13px] font-semibold">Linha de crédito</h3>
                <SplitStatus gap={splitGap(draft.lines)} />
              </div>
              <div className="grid gap-3 md:grid-cols-3">
                {LINES.map((key) => {
                  const share = percentOf(draft.lines[key]);
                  return (
                    <div
                      key={key}
                      className={cn(
                        "flex items-center justify-between gap-2 rounded-lg border px-3 py-2.5",
                        line === key && "border-expansion-bank bg-expansion-bank-soft",
                      )}
                    >
                      <button
                        type="button"
                        aria-pressed={line === key}
                        className="min-w-0 flex-1 truncate text-left text-[13px] font-medium"
                        onClick={() => setLine(key)}
                      >
                        {LINE_LABEL[key]}
                      </button>
                      <QuantityStepper
                        size="sm"
                        name={`a parte da linha ${LINE_LABEL[key]}`}
                        value={share}
                        step={5}
                        min={0}
                        max={100}
                        label={`${share.toLocaleString("pt-BR")}%`}
                        disabled={disabled}
                        onChange={(next) => edit({ lines: { ...draft.lines, [key]: String(next) } })}
                      />
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Notas */}
            <div className="grid gap-2">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="flex items-center gap-1 text-[13px]">
                  <span className="font-semibold">Nota de quem pede</span>
                  <InfoHint label="O que é a nota de crédito" topic="bank-credit-grades">
                    <p>
                      A nota diz a chance de a pessoa não pagar. AAA quase sempre paga e paga menos juro; CCC paga muito
                      juro e dá muito calote.
                    </p>
                  </InfoHint>
                  <span className="text-muted-foreground">· juro e calote da linha {LINE_LABEL[line]}</span>
                </h3>
                <SplitStatus gap={splitGap(draft.grades)} />
              </div>
              <CreditTable
                cells={panel.cells}
                line={line}
                grades={draft.grades}
                adjustment={draft.adjustment}
                demand={demand}
                disabled={disabled}
                onChange={(grades) => edit({ grades })}
              />
            </div>
          </div>
        </FundSection>

        <Debtors debtors={panel.debtors} />
      </div>

      <div className="grid gap-5">
        <FundSection title="Quanto arriscar">
          <div className="grid gap-4 divide-y [&>*:not(:last-child)]:pb-4">
            <RiskDial
              label="Juro do banco"
              hint={
                <InfoHint label="O que é o juro do banco">
                  <p>
                    Pontos ao ano acima ou abaixo do juro de mercado de cada nota. Vale para o público e para quem joga,
                    só nos empréstimos novos.
                  </p>
                </InfoHint>
              }
              value={draft.adjustment}
              text={
                draft.adjustment === 0 ? (
                  <span className="font-sans">{adjustmentText(0)}</span>
                ) : (
                  adjustmentText(draft.adjustment)
                )
              }
              min={-2}
              max={2}
              step={0.25}
              zones={PRICE_ZONES}
              ends={["−2 pt", "mercado", "+2 pt"]}
              note={
                <>
                  {askers > 100 ? "Para cada" : "De cada"} 100 pessoas que pediriam ao juro de mercado,{" "}
                  <b className="font-mono text-foreground">{askers}</b> pedem ao seu.
                </>
              }
              disabled={disabled}
              onChange={(adjustment) => edit({ adjustment })}
            />
            <RiskDial
              label={TARGET_BASEL.label}
              hint={<MetricHint metric={TARGET_BASEL} />}
              value={target}
              text={displayPercent(target / 100, 1)}
              min={minimum}
              max={Math.max(25, target)}
              step={0.5}
              zones={BASEL_ZONES}
              ends={[displayPercent(panel.minimum_basel, 1), `${Math.max(25, target)}%`]}
              note="O banco empresta até chegar nela."
              disabled={disabled}
              onChange={(value) => edit({ targetBasel: String(value).replace(".", ",") })}
            />
            <RiskDial
              label={CASH_RESERVE.label}
              hint={<MetricHint metric={CASH_RESERVE} />}
              value={cash}
              text={`${cash.toLocaleString("pt-BR")}%`}
              min={0}
              max={100}
              step={5}
              zones={CASH_ZONES}
              ends={["0%", "100%"]}
              note="Parte do CDB de liquidez diária que não vira empréstimo."
              disabled={disabled}
              onChange={(value) => edit({ cashReserve: String(value) })}
            />
            <SaveBar
              stacked
              label="Salvar crédito"
              reason={reason}
              pending={change.isPending}
              onSave={() => change.mutate(creditBody(draft), { onSuccess: () => setEdits(null) })}
            />
          </div>
        </FundSection>

        <Expectation effect={creditEffect(panel.cells, draft)} />
      </div>
    </div>
  );
}
