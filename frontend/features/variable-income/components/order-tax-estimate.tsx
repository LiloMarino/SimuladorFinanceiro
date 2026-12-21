import { InfoHint } from "@/shared/components/info-hint";
import { EXEMPT_SALES_LABEL, INCOME_TAX_RATE, salesMonthName } from "@/shared/lib/income-tax";
import { displayDate, displayMoney, displayPercent, parseLocalDate } from "@/shared/lib/utils/display";
import type { AssetClass, OrderPreview } from "@/types";

/** IR que a venda acrescenta ao mês, com a régua da isenção da classe (ação ou cripto). */
export function TaxEstimate({ preview, assetClass }: { preview: OrderPreview; assetClass: AssetClass }) {
  const sales = EXEMPT_SALES_LABEL[assetClass];
  const after = Number(preview.month_sales_after ?? 0);
  const limit = Number(preview.exemption_limit);
  // As vendas do mês só crescem com a venda de uma classe que tem isenção
  const before = sales ? after - Number(preview.total) : after;
  // A barra enche com vendas / limite; passando do limite, a marca recua para a posição real dele
  const scale = Math.max(after, limit) || 1;
  const taxed = Number(preview.tax) > 0;
  const due = preview.tax_due_date ? displayDate(parseLocalDate(preview.tax_due_date)) : null;
  const month = preview.tax_due_date ? salesMonthName(preview.tax_due_date) : null;
  const rate = displayPercent(INCOME_TAX_RATE[assetClass], 0);
  const profit = displayMoney(preview.profit ?? 0);

  return (
    <div className="grid gap-2 rounded-[10px] bg-warning-soft/60 p-3.5 text-[13px]">
      <div className="flex justify-between">
        <span className="flex items-center gap-1 font-semibold">
          IR estimado nessa venda
          <InfoHint label="Quando a venda paga IR" topic="sale-tax">
            O lucro paga IR quando as vendas de ações do mês passam de R$ 20 mil. FII, ETF, BDR e day trade pagam
            sempre.
          </InfoHint>
        </span>
        <span className={taxed ? "font-mono font-semibold text-destructive" : "font-mono font-semibold"}>
          {displayMoney(preview.tax ?? 0)}
        </span>
      </div>
      <div className="relative h-1.5 rounded-full bg-card">
        <span
          className={
            after > limit
              ? "absolute inset-y-0 left-0 rounded-full bg-warning"
              : "absolute inset-y-0 left-0 rounded-full bg-primary"
          }
          style={{ width: `${(after / scale) * 100}%` }}
        />
        <span className="absolute -top-1 h-3.5 w-0.5 bg-foreground" style={{ left: `${(limit / scale) * 100}%` }} />
      </div>
      <p className="text-muted-foreground">
        {sales && after > limit ? (
          <>
            Em {month} você já vendeu {displayMoney(before)} em {sales}; com esta venda vai a {displayMoney(after)},
            acima dos {displayMoney(limit)} isentos.{" "}
            {taxed ? (
              <>
                O lucro de <b className="font-mono text-foreground">{profit}</b> paga {rate}
                {due ? `, cobrado em ${due}` : ""}.
              </>
            ) : (
              "Sem lucro, não há imposto."
            )}
          </>
        ) : taxed ? (
          <>
            O lucro de <b className="font-mono text-foreground">{profit}</b> paga {rate}
            {due ? `, cobrado em ${due}` : ""}.{sales ? "" : " FII, ETF, BDR e day trade não têm isenção."}
          </>
        ) : (
          `As vendas de ${sales ?? "ações"} do mês ficam em ${displayMoney(after)}, dentro dos ${displayMoney(limit)} isentos: o lucro não paga IR.`
        )}
      </p>
    </div>
  );
}
