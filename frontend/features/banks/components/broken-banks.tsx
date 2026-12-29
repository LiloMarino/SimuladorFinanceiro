import { Badge } from "@/shared/components/ui/badge";
import { Card, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { displayIsoDate } from "@/shared/lib/utils/display";
import type { BankRoom } from "@/types";
import { BREAK_REASON_LABEL } from "../lib/bank-labels";

/** Os bancos que quebraram e ainda não pagaram quem aplicou neles. */
export function BrokenBanks({ broken, playerId }: { broken: BankRoom["broken"]; playerId: number }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Quebrados, à espera do pagamento</CardTitle>
      </CardHeader>
      <Table density="compact">
        <TableHeader>
          <TableRow>
            <TableHead>Banco</TableHead>
            <TableHead>Dono</TableHead>
            <TableHead>Por que quebrou</TableHead>
            <TableHead numeric>Quebrou em</TableHead>
            <TableHead numeric>FGC e rateio a partir de</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {broken.map((bank) => (
            <TableRow key={bank.id}>
              <TableCell wrap>
                <span className="flex flex-wrap items-center gap-2">
                  {bank.name}
                  <Badge variant="bank" size="sm">
                    {bank.ticker}
                  </Badge>
                </span>
              </TableCell>
              <TableCell>{bank.owner_player_id === playerId ? `${bank.owner} (você)` : bank.owner}</TableCell>
              <TableCell wrap>{BREAK_REASON_LABEL[bank.reason]}</TableCell>
              <TableCell numeric>{displayIsoDate(bank.broken_on)}</TableCell>
              <TableCell numeric>{displayIsoDate(bank.payday)}</TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </Card>
  );
}
