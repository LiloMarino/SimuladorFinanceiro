import { useState } from "react";
import { useSettledValue } from "@/shared/hooks/useSettledValue";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MarkedSlider } from "@/shared/components/marked-slider";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Field, FieldDescription, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Spinner } from "@/shared/components/ui/spinner";
import { displayMoney, displayNumber, displayResult } from "@/shared/lib/utils/display";
import { formatMoney, formatPositiveInteger } from "@/shared/lib/utils/format";
import type { CompanyPanel } from "@/types";
import { useChangeCompanyPlan } from "../hooks/mutations/useChangeCompanyPlan";
import { useCompanyPlanPreview } from "../hooks/queries/useCompanyPlanPreview";
import { SALES_LIMIT_SHORT } from "../lib/company-labels";
import { QUALITY } from "../lib/company-metrics";
import {
  capacityOf,
  planChanged,
  planFieldsOf,
  planRequestOf,
  productionWarning,
  upcomingPlan,
  type PlanFields,
} from "../lib/company-plan";

const PREVIEW_DEBOUNCE_MS = 400;
const PAYOUT_MARKS = [0, 25, 50, 75, 100].map((value) => ({ value, label: `${value}%` }));

type PlanCardProps = {
  panel: CompanyPanel;
};

/** O que o plano do formulário faria no mês de hoje, pela conta do servidor. */
function PlanPreview({ panel, fields }: { panel: CompanyPanel; fields: PlanFields }) {
  const settled = useSettledValue(fields, PREVIEW_DEBOUNCE_MS);
  const { preview, refused, isFetching } = useCompanyPlanPreview(panel.company_id, planRequestOf(settled));

  return (
    <div className="grid content-start gap-1 rounded-lg bg-subtle px-3 py-2.5">
      <span className="flex items-center gap-2 text-xs font-semibold tracking-wide text-muted-foreground uppercase">
        Com este plano, no mês de hoje
        {isFetching && <Spinner className="size-3" />}
      </span>
      {refused !== null ? (
        <Alert variant="destructive">
          <AlertDescription>{refused}</AlertDescription>
        </Alert>
      ) : !preview ? (
        <Skeleton className="h-40" />
      ) : (
        <>
          <KeyValueRow label="Vende" value={`${displayNumber(preview.sold, 0)} un.`} />
          <KeyValueRow label="Sobra no estoque" value={`${displayNumber(preview.stock_units, 0)} un.`} />
          <KeyValueRow label="Receita" value={displayMoney(preview.revenue)} />
          <KeyValueRow label="Caixa" value={displayResult(preview.cash_change)} />
          <KeyValueRow label="O que seguraria a venda" value={SALES_LIMIT_SHORT[preview.limit]} valueClassName="" />
          <KeyValueRow label="Lucro" value={displayResult(preview.profit)} total />
        </>
      )}
    </div>
  );
}

/** As quatro alavancas do dono, com a prévia do servidor antes de salvar. */
export function PlanCard({ panel }: PlanCardProps) {
  const upcoming = upcomingPlan(panel);
  // Sem edição, o formulário segue o plano que chega do servidor; a edição fica até salvar
  const [edit, setEdit] = useState<PlanFields | null>(null);
  const fields = edit ?? planFieldsOf(upcoming);
  const change = useChangeCompanyPlan(panel.company_id);
  const request = planRequestOf(fields);
  const update = (patch: Partial<PlanFields>) => setEdit({ ...fields, ...patch });
  const warning = request === null ? null : productionWarning(panel, request.production);
  const changed = planChanged(fields, upcoming);
  const reason = request === null ? "Dê um preço ao produto." : !changed ? "Nada mudou no plano." : null;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Plano do mês seguinte</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid gap-5 2xl:grid-cols-[1fr_minmax(16rem,20rem)]">
          <div className="grid content-start gap-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <Field>
                <FieldLabel htmlFor="plan-price">Preço por unidade</FieldLabel>
                <Input
                  id="plan-price"
                  numeric
                  inputMode="decimal"
                  placeholder="R$ 0,00"
                  value={fields.price}
                  onChange={(event) => update({ price: formatMoney(event.target.value) })}
                />
                <FieldDescription>
                  O preço médio do setor é {displayMoney(panel.sector_info.average_price)}.
                </FieldDescription>
              </Field>

              <Field data-invalid={warning !== null}>
                <FieldLabel htmlFor="plan-production">Produção por mês</FieldLabel>
                <Input
                  id="plan-production"
                  numeric
                  inputMode="numeric"
                  placeholder="0"
                  value={fields.production}
                  onChange={(event) => update({ production: formatPositiveInteger(event.target.value) })}
                />
                <FieldDescription>
                  {warning ?? `As fábricas prontas fazem até ${displayNumber(capacityOf(panel), 0)} unidades por mês.`}
                </FieldDescription>
              </Field>

              <Field>
                <FieldLabel htmlFor="plan-quality">Gasto com qualidade por mês</FieldLabel>
                <Input
                  id="plan-quality"
                  numeric
                  inputMode="decimal"
                  placeholder="R$ 0,00"
                  value={fields.qualityBudget}
                  onChange={(event) => update({ qualityBudget: formatMoney(event.target.value) })}
                />
                <FieldDescription>
                  A qualidade hoje é {QUALITY.format(panel.quality)}, com 1 na média do setor. Ela anda devagar até o
                  nível que o gasto sustenta.
                </FieldDescription>
              </Field>

              <Field>
                <FieldLabel>Retirada do lucro: {fields.payout}%</FieldLabel>
                <MarkedSlider
                  aria-label="Parte do lucro retirada"
                  value={fields.payout}
                  onValueChange={(payout) => update({ payout })}
                  min={0}
                  max={100}
                  step={5}
                  marks={PAYOUT_MARKS}
                />
                <FieldDescription>
                  {panel.listed
                    ? "O que vai aos acionistas no fim do mês, pela parte de cada um; o resto fica no caixa."
                    : "O que sai para você no fim do mês; o resto fica no caixa."}
                </FieldDescription>
              </Field>
            </div>

            <div className="flex flex-wrap items-center gap-3">
              <DisabledHint reason={reason}>
                <Button
                  variant="company"
                  disabled={reason !== null || change.isPending}
                  onClick={() => request && change.mutate(request, { onSuccess: () => setEdit(null) })}
                >
                  {change.isPending && <Spinner />}
                  Salvar plano
                </Button>
              </DisabledHint>
              {edit !== null && changed && (
                <Button variant="ghost" onClick={() => setEdit(null)}>
                  Desfazer
                </Button>
              )}
              <span className="text-xs text-muted-foreground">Vale a partir do mês seguinte.</span>
            </div>
          </div>

          <PlanPreview panel={panel} fields={fields} />
        </div>
      </CardContent>
    </Card>
  );
}
