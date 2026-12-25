import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { HOLDING_CLASSES } from "@/shared/lib/holding-classes";
import { displayMoney, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";

type Positions = NonNullable<FundDetails["positions"]>;

/** O preço de cada unidade da posição; a que não se conta em unidades fica sem. */
function unitPrice(position: Positions[number]) {
  const quantity = Number(position.quantity ?? 0);
  return quantity === 0 ? "—" : displayMoney(Number(position.value) / quantity);
}

type FundPositionsTableProps = {
  positions: Positions;
  /** A coluna do preço, da carteira de hoje */
  withPrice?: boolean;
};

/** As posições da carteira da gestora: ativo, classe, quantidade, valor e fatia do patrimônio. */
export function FundPositionsTable({ positions, withPrice = false }: FundPositionsTableProps) {
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead wrap>Ativo</TableHead>
          <TableHead>Classe</TableHead>
          <TableHead numeric>Quantidade</TableHead>
          {withPrice && <TableHead numeric>Preço</TableHead>}
          <TableHead numeric>Valor</TableHead>
          <TableHead numeric>Fatia</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {positions.map((position) => (
          <TableRow key={`${position.asset_class}-${position.ticker ?? position.name}`}>
            <TableCell wrap>
              <span className="grid">
                <b className="font-semibold">{position.ticker ?? position.name}</b>
                {position.ticker && <span className="text-xs text-muted-foreground">{position.name}</span>}
              </span>
            </TableCell>
            <TableCell>{HOLDING_CLASSES[position.asset_class].label}</TableCell>
            <TableCell numeric>{position.quantity === null ? "—" : displayQuantity(position.quantity)}</TableCell>
            {withPrice && <TableCell numeric>{unitPrice(position)}</TableCell>}
            <TableCell numeric>{displayMoney(position.value)}</TableCell>
            <TableCell numeric>{displayPercent(position.fraction, 1)}</TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}
