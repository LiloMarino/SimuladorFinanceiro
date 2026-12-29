import { useState } from "react";
import { Info } from "lucide-react";
import { toast } from "sonner";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { PurchaseDialog } from "@/shared/components/purchase-dialog";
import { useBuyFixedIncome } from "@/shared/hooks/mutations/useBuyFixedIncome";
import { useFixedIncomeProjection } from "@/shared/hooks/queries/useFixedIncomeProjection";
import { normalizeNumberString } from "@/shared/lib/utils";
import { formatMoney } from "@/shared/lib/utils/format";
import { displayMoney } from "@/shared/lib/utils/display";
import type { TreasuryTitle } from "@/types";
import { baseRateCaption, displayDay, displayMonthYear, percentOf, pointsOf, treasuryRateLabel } from "../lib/treasury";

type BuyDialogProps = {
  title: TreasuryTitle;
  onClose: () => void;
};

/** A compra de um título: o valor, a taxa que fica travada e o que o título devolve se for até o vencimento. */
export function BuyDialog({ title, onClose }: BuyDialogProps) {
  const [amountText, setAmountText] = useState(formatMoney("0"));
  const amountString = normalizeNumberString(amountText);
  const amount = Number(amountString) || 0;

  const { data: quote } = useFixedIncomeProjection(title.asset_uuid, amountString);
  const buy = useBuyFixedIncome(title.asset_uuid);

  const cash = quote ? Number(quote.cash_before) : 0;
  const zero = amount <= 0;
  const overCash = quote !== undefined && amount > cash;
  // O que falta para investir: vai sob o campo e na dica do botão
  const blockedReason = zero
    ? "Digite quanto quer investir."
    : overCash
      ? `Você tem ${displayMoney(cash)} em caixa.`
      : null;

  const submit = () =>
    buy.mutate(
      { quantity: amountString },
      {
        onSuccess: () => {
          toast.success(`${displayMoney(amount)} investidos no ${title.name}`);
          onClose();
        },
      },
    );

  return (
    <PurchaseDialog
      title={`Investir no ${title.name}`}
      description={`Vence em ${displayDay(title.maturity_date)} · à venda até ${displayMonthYear(title.sold_until)}`}
      id="treasury-buy-amount"
      kind="treasury-buy"
      value={amountText}
      onChange={setAmountText}
      // Atalhos: as frações valem sobre o caixa
      max={quote ? cash : undefined}
      baseLabel="do caixa"
      limitLabel="caixa"
      amount={amount}
      blockedReason={blockedReason}
      pending={buy.isPending}
      onSubmit={submit}
      onClose={onClose}
    >
      {/* Taxa travada */}
      <div className="flex items-center justify-between gap-3 rounded-lg border border-border px-3.5 py-3">
        <div className="grid gap-0.5">
          <span className="text-xs font-medium text-muted-foreground">Taxa travada na compra</span>
          <span className="text-xs text-muted-foreground">
            {Number(title.premium) === 0 ? (
              "0 de prêmio"
            ) : (
              <>
                {baseRateCaption(title.rate_index, title.base_rate)}{" "}
                <b className="font-semibold text-warning">{pointsOf(title.premium)} prêmio</b>
              </>
            )}{" "}
            · revista todo mês para quem compra depois
          </span>
        </div>
        <b className="font-mono text-lg font-semibold whitespace-nowrap">
          {treasuryRateLabel(title.rate_index, title.rate)}
        </b>
      </div>

      {/* Se esperar até o vencimento */}
      <div className="grid gap-1 rounded-lg border border-info-border bg-info-soft/50 px-3.5 py-3">
        <b className="text-[13px] font-semibold">
          Se esperar até {quote ? displayDay(quote.redemption_date) : displayDay(title.maturity_date)}
        </b>
        <div>
          <KeyValueRow
            label="Valor no vencimento"
            value={quote?.gross_amount && !zero ? displayMoney(quote.gross_amount) : "—"}
          />
          <KeyValueRow
            label={`IR, ${quote ? percentOf(quote.income_tax_rate) : "—"} do ganho`}
            value={quote?.income_tax && !zero ? displayMoney(quote.income_tax) : "—"}
          />
          <KeyValueRow
            total
            label="Você recebe"
            value={quote?.net_amount && !zero ? displayMoney(quote.net_amount) : "—"}
          />
        </div>
      </div>

      <Alert variant="info">
        <Info />
        <AlertTitle>Dá para vender antes, pelo preço do dia</AlertTitle>
        <AlertDescription>
          {title.rate_index === "SELIC"
            ? "O Tesouro Selic vale o que acumulou: vender antes não tem perda nem ganho de marcação."
            : "Se a taxa do Tesouro subir depois da sua compra, o título vale menos até o vencimento; se cair, vale mais."}
        </AlertDescription>
      </Alert>
    </PurchaseDialog>
  );
}
