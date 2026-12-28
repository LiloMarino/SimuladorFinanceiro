import { QuantityStepper } from "@/shared/components/quantity-stepper";
import { StackedBar } from "@/shared/components/stacked-bar";
import { AmountShortcuts } from "@/shared/components/amount-shortcuts";
import { Input } from "@/shared/components/ui/input";
import { Switch } from "@/shared/components/ui/switch";
import { TableCell, TableRow } from "@/shared/components/ui/table";
import { displayMoney, displayMoneyCompact } from "@/shared/lib/utils/display";
import { formatMoney } from "@/shared/lib/utils/format";
import type { BankPanel } from "@/types";
import { useCapturePreview } from "../hooks/queries/useCapturePreview";
import { percentOf } from "../lib/bank-credit";
import { typedRate, type CaptureDraft } from "../lib/bank-capture";
import { LINE_LABEL, PRODUCT_LABEL } from "../lib/bank-labels";

type CaptureRowProps = {
  panel: BankPanel;
  info: BankPanel["products"][number];
  value: CaptureDraft[string];
  disabled: boolean;
  /** Os atalhos de valor ficam abertos embaixo da linha cujo limite o dono está mudando */
  editing: boolean;
  onEdit: () => void;
  onChange: (value: CaptureDraft[string]) => void;
};

/** Como o dinheiro aplicado no título pode sair e, na LCI e na LCA, até onde ele cabe. */
function terms({ panel, info }: Pick<CaptureRowProps, "panel" | "info">): string {
  const { term_months: term, backing_line: backing } = info;
  const exit = term === null ? "saca quando quiser" : `preso ${term} meses`;
  if (backing === null) return exit;
  // O lastro conta o crédito da linha, atrasado incluído
  const credit = panel.cells
    .filter((cell) => cell.line === backing)
    .reduce((total, cell) => total + Number(cell.current) + Number(cell.overdue), 0);
  return `${exit}, até o crédito ${LINE_LABEL[backing].toLowerCase()} (${displayMoneyCompact(credit)})`;
}

/** Um título que o banco vende: se está à venda, quanto paga, quanto entra por mês e quanto já está aplicado. */
export function CaptureRow({ panel, info, value, disabled, editing, onEdit, onChange }: CaptureRowProps) {
  const { product, rate_cap: cap } = info;
  const label = PRODUCT_LABEL[product];
  const rate = percentOf(value.rate);
  const { data: preview } = useCapturePreview(panel.id, product, typedRate(value.rate, cap));
  // O captado vem do painel, que chega a cada pregão; a prévia responde à taxa digitada
  const held = Number(panel.public_deposits[product] ?? 0);
  const target = Number(preview?.target ?? 0);

  return (
    <>
      <TableRow {...(editing ? { variant: "editing" as const } : {})}>
        <TableCell wrap>
          <span className="grid min-w-36">
            <b className="font-semibold">{label}</b>
            <span className="text-xs text-muted-foreground">{terms({ panel, info })}</span>
          </span>
        </TableCell>
        <TableCell>
          <Switch
            aria-label={`Vender ${label}`}
            checked={value.enabled}
            disabled={disabled}
            onCheckedChange={(enabled) => onChange({ ...value, enabled })}
          />
        </TableCell>
        <TableCell>
          <span className="flex items-center gap-2">
            <QuantityStepper
              size="sm"
              name={`a taxa de ${label}`}
              value={rate}
              step={1}
              min={50}
              max={Math.round(Number(cap) * 100)}
              label={`${rate.toLocaleString("pt-BR")}%`}
              disabled={disabled}
              onChange={(next) => onChange({ ...value, rate: String(next) })}
            />
            <span className="text-xs text-muted-foreground">do CDI</span>
          </span>
        </TableCell>
        <TableCell>
          <Input
            numeric
            inputMode="decimal"
            placeholder="R$ 0,00"
            aria-label={`Limite por mês de ${label}`}
            className="w-40"
            value={value.volume}
            disabled={disabled}
            onFocus={onEdit}
            onChange={(event) => onChange({ ...value, volume: formatMoney(event.target.value) })}
          />
        </TableCell>
        <TableCell numeric>
          <span className="grid justify-items-end gap-1">
            <b className="font-semibold">{displayMoney(held)}</b>
            {preview && (
              <>
                <StackedBar
                  className="w-24"
                  segments={[
                    { key: "held", fraction: target > 0 ? Math.min(held / target, 1) : 1, color: "bg-expansion-bank" },
                  ]}
                />
                <span className="text-xs text-muted-foreground">
                  {held > target
                    ? `vai sair ${displayMoneyCompact(held - target)}`
                    : `de ${displayMoneyCompact(target)}`}
                </span>
              </>
            )}
          </span>
        </TableCell>
      </TableRow>

      {/* Atalhos do limite por mês */}
      {editing && !disabled && (
        <TableRow variant="editing">
          <TableCell colSpan={5} wrap>
            <div className="max-w-xl">
              <AmountShortcuts
                kind="bank-capture-limit"
                defaultMode="money"
                value={value.volume}
                onChange={(volume) => onChange({ ...value, volume })}
                max={preview ? Math.max(0, target - held) : undefined}
                baseLabel="do que ainda falta entrar"
                limitLabel="o que o público ainda quer"
                fixed={[1000, 5000, 10_000]}
                maxLabel="Máx"
              />
            </div>
          </TableCell>
        </TableRow>
      )}
    </>
  );
}
