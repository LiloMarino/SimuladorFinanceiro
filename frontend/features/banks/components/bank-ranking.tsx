import { MetricLabel } from "@/shared/components/metric-hint";
import { Badge } from "@/shared/components/ui/badge";
import { Card } from "@/shared/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { displayMoney } from "@/shared/lib/utils/display";
import type { BankRoom } from "@/types";
import { MARKET_SHARE } from "../lib/bank-metrics";

type BankRankingProps = {
  ranking: BankRoom["ranking"];
  playerId: number;
};

/** Os bancos da sala no meio dos bancões, do maior crédito para o menor. */
export function BankRanking({ ranking, playerId }: BankRankingProps) {
  return (
    <section className="grid gap-3">
      {/* Cabeçalho do ranking */}
      <div className="grid gap-1">
        <h2 className="text-lg font-bold">Ranking de crédito</h2>
        <p className="text-[13px] text-muted-foreground">
          Quem mais empresta no mercado da sala. Os bancões dividem o que os bancos da sala não emprestaram, na
          proporção que cada um tem no Brasil.
        </p>
      </div>

      {/* Listagem do ranking */}
      <Card size="flush">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead numeric>Posição</TableHead>
              <TableHead>Banco</TableHead>
              <TableHead>Dono</TableHead>
              <TableHead numeric>Crédito dado</TableHead>
              <TableHead numeric>
                <MetricLabel metric={MARKET_SHARE} />
              </TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {ranking.map((row) => {
              const mine = row.owner_player_id === playerId;
              return (
                <TableRow key={row.bank_id ?? row.name} variant={mine ? "current" : "default"}>
                  <TableCell numeric>{row.position}º</TableCell>
                  <TableCell wrap>{row.name}</TableCell>
                  <TableCell>
                    {row.owner === null ? (
                      <Badge variant="secondary" size="sm">
                        Bancão
                      </Badge>
                    ) : mine ? (
                      `${row.owner} (você)`
                    ) : (
                      row.owner
                    )}
                  </TableCell>
                  <TableCell numeric>{displayMoney(row.credit)}</TableCell>
                  <TableCell numeric>{MARKET_SHARE.format(row.share)}</TableCell>
                </TableRow>
              );
            })}
          </TableBody>
        </Table>
      </Card>
    </section>
  );
}
