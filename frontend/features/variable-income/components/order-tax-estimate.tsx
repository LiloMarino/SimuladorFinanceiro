import { Fragment } from "react";
import { InfoHint } from "@/shared/components/info-hint";
import { salesMonthName } from "@/shared/lib/income-tax";
import {
  displayDate,
  displayMoney,
  displayMoneyWhole,
  displayPercent,
  parseLocalDate,
} from "@/shared/lib/utils/display";
import type { AssetClass, OrderPreview } from "@/types";

/** IR que a venda acrescenta ao mês, com a régua da isenção da classe quando ela tem uma. */
export function TaxEstimate({ preview, assetClass }: { preview: OrderPreview; assetClass: AssetClass }) {
  const noun = assetClass === "CRYPTO" ? "cripto" : "ações";
  const before = Number(preview.month_sales_before ?? 0);
  const after = Number(preview.month_sales_after ?? 0);
  // O teto é nulo na classe sem isenção e zero quando o governo acabou com ela
  const limit = Number(preview.exemption_limit ?? 0);
  const overLimit = after > limit;
  // A barra enche com vendas / limite; passando do limite, a marca recua para a posição real dele
  const scale = Math.max(after, limit) || 1;
  const tax = Number(preview.tax ?? 0);
  const due = preview.tax_due_date ? displayDate(parseLocalDate(preview.tax_due_date)) : null;
  const month = preview.tax_due_date ? salesMonthName(preview.tax_due_date) : null;

  return (
    <div className="grid gap-2 rounded-[10px] bg-warning-soft/60 p-3.5 text-[13px]">
      <div className="flex justify-between">
        <span className="flex items-center gap-1 font-semibold">
          IR estimado nessa venda
          <InfoHint label="Quando a venda paga IR" topic="sale-tax">
            {preview.exemption_limit === null ? (
              "Aqui não há isenção: todo lucro paga IR, depois de descontados os prejuízos anteriores."
            ) : limit > 0 ? (
              <>
                O lucro paga IR quando as vendas de {noun} do mês passam de {displayMoneyWhole(limit)}.
                {assetClass !== "CRYPTO" && " Day trade (comprar e vender no mesmo dia) paga sempre."}
              </>
            ) : (
              `Hoje não há isenção nas vendas de ${noun}: todo lucro paga IR.`
            )}
          </InfoHint>
        </span>
        <span className={tax > 0 ? "font-mono font-semibold text-destructive" : "font-mono font-semibold"}>
          {displayMoney(tax)}
        </span>
      </div>
      {limit > 0 && (
        <div className="relative h-1.5 rounded-full bg-card">
          <span
            className={
              overLimit
                ? "absolute inset-y-0 left-0 rounded-full bg-warning"
                : "absolute inset-y-0 left-0 rounded-full bg-primary"
            }
            style={{ width: `${(after / scale) * 100}%` }}
          />
          <span className="absolute -top-1 h-3.5 w-0.5 bg-foreground" style={{ left: `${(limit / scale) * 100}%` }} />
        </div>
      )}
      <p className="text-muted-foreground">
        {limit > 0 && overLimit && (
          <>
            {before > 0
              ? `Em ${month} você já vendeu ${displayMoney(before)} em ${noun}; com esta venda vai a ${displayMoney(after)}, `
              : `Esta venda soma ${displayMoney(after)} em ${noun} no mês, `}
            acima dos {displayMoney(limit)} isentos.{" "}
          </>
        )}
        {tax > 0 ? (
          <TaxedProfit preview={preview} charged={due ? `, cobrado em ${due}` : ""} />
        ) : tax < 0 ? (
          `Esta venda reduz em ${displayMoney(-tax)} o imposto do mês.`
        ) : (
          untaxedReason(preview, noun)
        )}
      </p>
    </div>
  );
}

/** O lucro que a venda põe na conta do imposto, por alíquota; sem partes, só o valor do imposto. */
function TaxedProfit({ preview, charged }: { preview: OrderPreview; charged: string }) {
  const parts = preview.tax_parts;
  if (parts.length === 0) {
    return `Esta venda acrescenta ${displayMoney(preview.tax ?? 0)} ao imposto do mês${charged}.`;
  }

  const profit = (value: string) => <b className="font-mono text-foreground">{displayMoney(value)}</b>;
  const rate = (value: string) => displayPercent(value, 2, { trim: true });
  const [first] = parts;

  if (parts.length === 1 && first) {
    return (
      <>
        {profit(first.profit)} de lucro do mês passam a pagar {rate(first.rate)}
        {charged}.
      </>
    );
  }
  return (
    <>
      Do lucro do mês, passam a pagar imposto{" "}
      {parts.map((part, index) => (
        <Fragment key={part.rate}>
          {index > 0 && (index === parts.length - 1 ? " e " : ", ")}
          {profit(part.profit)} a {rate(part.rate)}
        </Fragment>
      ))}
      {charged}.
    </>
  );
}

/** Por que a venda não acrescenta imposto. */
function untaxedReason(preview: OrderPreview, noun: string) {
  switch (preview.tax_free_cause) {
    case "no_profit":
      return "Sem lucro, não há imposto.";
    case "loss":
      return "Um prejuízo anterior cobre o lucro: não há imposto.";
    case "day_trade_loss":
      return "Para o imposto, você está vendendo o que comprou hoje, por menos do que pagou: não há lucro a taxar.";
    case "exempt_sector":
      return "O governo isentou o setor deste ativo: o lucro não paga IR.";
    case "exempt_sales":
      return `As vendas de ${noun} do mês ficam em ${displayMoney(preview.month_sales_after ?? 0)}, dentro dos ${displayMoney(preview.exemption_limit ?? 0)} isentos: o lucro não paga IR.`;
    default:
      return "Esta venda não muda o imposto do mês.";
  }
}
