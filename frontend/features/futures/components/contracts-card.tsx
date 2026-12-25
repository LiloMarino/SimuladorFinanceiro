import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { FUTURE_CONTRACT_TEXT, futurePriceText } from "@/shared/lib/derivative-text";
import { displayMoneyWhole, displayShortDate } from "@/shared/lib/utils/display";
import type { FutureContractsPage } from "@/types";

type ContractsCardProps = {
  contracts: FutureContractsPage["contracts"];
  /** O código do contrato que está na boleta */
  selected: string;
  onSelect: (code: string) => void;
};

/** Os contratos à venda; a linha escolhida é a da boleta. */
export function ContractsCard({ contracts, selected, onSelect }: ContractsCardProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Contratos</CardTitle>
      </CardHeader>
      <CardContent>
        <Table density="compact">
          <TableHeader>
            <TableRow>
              <TableHead>Contrato</TableHead>
              <TableHead>Vence</TableHead>
              <TableHead numeric>Preço</TableHead>
              <TableHead numeric>Garantia</TableHead>
              <TableHead numeric>Cada 1%</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {contracts.map((quote) => {
              const text = FUTURE_CONTRACT_TEXT[quote.contract];
              return (
                <TableRow
                  key={quote.code}
                  variant={quote.code === selected ? "highlight" : "default"}
                  aria-selected={quote.code === selected}
                  onActivate={() => onSelect(quote.code)}
                >
                  <TableCell>
                    <b className="block">{text.short}</b>
                    <span className="text-xs text-muted-foreground">
                      {text.detail} · {quote.code}
                    </span>
                  </TableCell>
                  <TableCell>{displayShortDate(quote.expiry)}</TableCell>
                  <TableCell numeric>{futurePriceText(quote.contract, quote.price)}</TableCell>
                  <TableCell numeric>{displayMoneyWhole(quote.guarantee)}</TableCell>
                  <TableCell numeric>±{displayMoneyWhole(quote.per_percent)}</TableCell>
                </TableRow>
              );
            })}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  );
}
