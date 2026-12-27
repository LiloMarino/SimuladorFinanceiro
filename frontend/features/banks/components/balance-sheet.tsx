import { KeyValueRow } from "@/shared/components/key-value-row";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { displayMoney, displaySignedMoney } from "@/shared/lib/utils/display";
import type { BankPanel } from "@/types";
import { PRODUCT_LABEL } from "../lib/bank-labels";

/** O que um grupo de dívidas soma por título, só os que têm saldo. */
function Debts({ title, balances }: { title: string; balances: BankPanel["public_deposits"] }) {
  const owed = Object.entries(balances).filter(([, amount]) => Number(amount) > 0);

  return (
    <div>
      <span className="text-xs font-semibold text-muted-foreground">{title}</span>
      {owed.length === 0 ? (
        <KeyValueRow label="Nenhum" value={displayMoney(0)} />
      ) : (
        owed.map(([product, amount]) => (
          <KeyValueRow
            key={product}
            label={PRODUCT_LABEL[product as keyof typeof PRODUCT_LABEL]}
            value={displayMoney(amount)}
          />
        ))
      )}
    </div>
  );
}

/** O balanço em dois lados, fechando no patrimônio. */
export function BalanceSheet({ panel }: { panel: BankPanel }) {
  const assets =
    Number(panel.cash) + Number(panel.credit_current) + Number(panel.credit_overdue) + Number(panel.player_loans);
  const equity = Number(panel.equity);

  return (
    <Card>
      <CardHeader>
        <CardTitle>Balanço de hoje</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid items-start gap-x-8 gap-y-4 sm:grid-cols-2">
          <section className="grid gap-2">
            <h3 className="text-[13px] font-semibold">O que o banco tem</h3>
            <div>
              <KeyValueRow label="Caixa" value={displayMoney(panel.cash)} />
              <KeyValueRow label="Crédito em dia" value={displayMoney(panel.credit_current)} />
              <KeyValueRow label="Crédito em atraso" value={displayMoney(panel.credit_overdue)} />
              <KeyValueRow label="Empréstimos a jogadores" value={displayMoney(panel.player_loans)} />
              <KeyValueRow label="Total" value={displayMoney(assets)} total />
            </div>
          </section>
          <section className="grid gap-2">
            <h3 className="text-[13px] font-semibold">O que ele deve</h3>
            <Debts title="Depósitos do público" balances={panel.public_deposits} />
            <Debts title="Títulos com jogadores" balances={panel.player_securities} />
            <div>
              <KeyValueRow label="Imposto do mês" value={displayMoney(panel.tax)} />
              <KeyValueRow label="Total" value={displayMoney(assets - equity)} total />
            </div>
          </section>
        </div>
        <KeyValueRow
          label="Patrimônio: o que tem menos o que deve"
          value={displaySignedMoney(equity)}
          total
          className="mt-4"
        />
      </CardContent>
    </Card>
  );
}
