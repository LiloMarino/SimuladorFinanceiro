import { useId } from "react";
import { MetricHint } from "@/shared/components/metric-hint";
import { StackedBar } from "@/shared/components/stacked-bar";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Field, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { Switch } from "@/shared/components/ui/switch";
import { displayMoney, displayPercent } from "@/shared/lib/utils/display";
import { formatMoney } from "@/shared/lib/utils/format";
import type { BankPanel } from "@/types";
import { useCapturePreview } from "../hooks/queries/useCapturePreview";
import { typedRate, type CaptureDraft } from "../lib/bank-capture";
import { LINE_LABEL, PRODUCT_LABEL } from "../lib/bank-labels";
import { lendingStatus } from "../lib/bank-limit";
import { CDI_SHARE } from "../lib/bank-metrics";
import { PercentField } from "./percent-field";

type CaptureCardProps = {
  panel: BankPanel;
  info: BankPanel["products"][number];
  value: CaptureDraft[string];
  onChange: (value: CaptureDraft[string]) => void;
  disabled: boolean;
};

/** Quanto o público quer ter no título à taxa digitada. */
function Preview({
  panel,
  product,
  rate,
}: {
  panel: BankPanel;
  product: CaptureCardProps["info"]["product"];
  rate: number | null;
}) {
  const { data: preview } = useCapturePreview(panel.id, product, rate);
  const { blocked } = lendingStatus(panel);

  if (rate === null || !preview) {
    return <p className="text-xs text-muted-foreground">Digite uma taxa para ver quanto o público quer aplicar.</p>;
  }

  const flow = Number(preview.first_month);
  return (
    <p className="rounded-lg bg-subtle px-3 py-2.5 text-xs text-muted-foreground" data-testid={`preview-${product}`}>
      A essa taxa o público quer ter <b className="text-foreground">{displayMoney(preview.target)}</b> neste título;
      hoje tem {displayMoney(preview.held)}.{" "}
      {flow > 0 && blocked && "Nada entra enquanto a Basileia estiver abaixo do mínimo."}
      {flow > 0 && !blocked && `No primeiro mês entrariam cerca de ${displayMoney(flow)}, sem contar o seu limite.`}
      {flow < 0 && `No primeiro mês sairiam cerca de ${displayMoney(-flow)}.`}
    </p>
  );
}

/** Um título que o banco vende: se está à venda, quanto paga, quanto pode entrar por mês e o que já vendeu. */
export function CaptureCard({ panel, info, value, onChange, disabled }: CaptureCardProps) {
  const id = useId();
  const { product, rate_cap: cap, term_months: term, backing_line: backing } = info;
  const label = PRODUCT_LABEL[product];
  const rate = typedRate(value.rate, cap);
  const issuance = panel.issuances.find((item) => item.product === product);
  // A LCI e a LCA só existem com crédito da linha que as lastreia, atrasado incluído
  const backingCredit = panel.cells
    .filter((cell) => cell.line === backing)
    .reduce((total, cell) => total + Number(cell.current) + Number(cell.overdue), 0);
  const sold = issuance && Number(issuance.volume) > 0 ? Number(issuance.sold) / Number(issuance.volume) : 0;

  return (
    <Card>
      <CardHeader>
        <div className="flex items-start justify-between gap-3">
          <div className="grid gap-0.5">
            <CardTitle>{label}</CardTitle>
            <span className="text-xs text-muted-foreground">
              {term === null ? "O aplicador saca quando quiser" : `O dinheiro fica ${term} meses, até o vencimento`}
            </span>
          </div>
          <Switch
            aria-label={`Vender ${label}`}
            checked={value.enabled}
            disabled={disabled}
            onCheckedChange={(enabled) => onChange({ ...value, enabled })}
          />
        </div>
      </CardHeader>
      <CardContent>
        <div className="grid gap-4">
          <div className="grid gap-3">
            <PercentField
              id={`${id}-rate`}
              label={
                <span className="inline-flex items-center gap-1">
                  Taxa
                  <MetricHint metric={CDI_SHARE} />
                </span>
              }
              unit="% do CDI"
              value={value.rate}
              disabled={disabled}
              invalid={value.rate !== "" && Number(value.rate.replace(",", ".")) / 100 > Number(cap)}
              note={`até ${displayPercent(cap, 0)} do CDI`}
              onChange={(next) => onChange({ ...value, rate: next })}
            />
            <Field data-disabled={disabled}>
              <FieldLabel htmlFor={`${id}-volume`}>Entra até por mês</FieldLabel>
              <Input
                id={`${id}-volume`}
                numeric
                inputMode="decimal"
                placeholder="R$ 0,00"
                value={value.volume}
                disabled={disabled}
                onChange={(event) => onChange({ ...value, volume: formatMoney(event.target.value) })}
              />
            </Field>
          </div>

          <Preview panel={panel} product={product} rate={rate} />

          {backing !== null && (
            <p className="text-xs text-muted-foreground">
              Só cabe até o crédito {LINE_LABEL[backing].toLowerCase()} do banco: hoje {displayMoney(backingCredit)}.
            </p>
          )}

          {/* Emissão à venda */}
          {issuance ? (
            <div className="grid gap-1.5">
              <StackedBar segments={[{ key: "sold", fraction: Math.min(sold, 1), color: "bg-expansion-bank" }]} />
              <p className="text-xs text-muted-foreground">
                Vendidos {displayMoney(issuance.sold)} de {displayMoney(issuance.volume)} a{" "}
                {displayPercent(issuance.rate, 1, { trim: true })} do CDI. Dá para aplicar mais{" "}
                <b className="text-foreground">{displayMoney(issuance.available)}</b>.
              </p>
            </div>
          ) : (
            <p className="text-xs text-muted-foreground">Nada à venda agora.</p>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
