import { KeyValueRow } from "@/shared/components/key-value-row";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { displayMoney, displayNumber, displaySignedMoney } from "@/shared/lib/utils/display";
import type { CompanyPanel } from "@/types";

/** O balanço de hoje: o que a empresa tem, o que deve e o patrimônio. */
export function BalanceCard({ panel }: { panel: CompanyPanel }) {
  const { balance } = panel;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Balanço de hoje</CardTitle>
      </CardHeader>
      <CardContent>
        <KeyValueRow label="Caixa" value={displayMoney(balance.cash)} />
        <KeyValueRow
          label="Estoque"
          note={`${displayNumber(balance.stock_units, 0)} unidades pelo custo médio`}
          value={displayMoney(balance.stock_value)}
        />
        <KeyValueRow
          label="Fábricas"
          note={`${panel.factories.length === 1 ? "1 fábrica" : `${panel.factories.length} fábricas`}, pelo valor que resta depois do desgaste`}
          value={displayMoney(balance.factories_value)}
        />
        <KeyValueRow label="Dívida" value={displayMoney(balance.debt)} />
        <KeyValueRow label="Patrimônio" value={displaySignedMoney(balance.equity)} total />
      </CardContent>
    </Card>
  );
}
