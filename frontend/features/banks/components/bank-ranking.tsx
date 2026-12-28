import { ExpansionEmblem } from "@/shared/components/expansion-emblem";
import { MetricHint, MetricLabel } from "@/shared/components/metric-hint";
import { Badge } from "@/shared/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Progress } from "@/shared/components/ui/progress";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { BASEL } from "@/shared/lib/bank-metrics";
import { displayMoneyCompact } from "@/shared/lib/utils/display";
import type { BankRoom } from "@/types";
import { MARKET_SHARE } from "../lib/bank-metrics";

type BankRankingProps = {
  ranking: BankRoom["ranking"];
  /** Os bancos de jogador da sala, de onde saem o ticker e a Basileia da linha deles */
  banks: BankRoom["banks"];
  playerId: number;
};

/** Os bancos da sala no meio dos bancões, do maior crédito para o menor. */
export function BankRanking({ ranking, banks, playerId }: BankRankingProps) {
  // A barra da maior fatia ocupa a coluna inteira e as outras são proporcionais a ela
  const largest = Math.max(...ranking.map((row) => Number(row.share)), 0);

  return (
    <Card>
      <CardHeader>
        <CardTitle>Ranking de crédito</CardTitle>
        <CardDescription>Quem mais empresta no mercado da sala, com os bancões.</CardDescription>
      </CardHeader>
      <CardContent>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Posição</TableHead>
              <TableHead>Banco</TableHead>
              <TableHead>Dono</TableHead>
              <TableHead numeric>
                <MetricLabel metric={BASEL} />
              </TableHead>
              <TableHead numeric>Emprestado</TableHead>
              <TableHead className="w-1/4">
                <span className="inline-flex items-center gap-1">
                  Fatia do crédito
                  <MetricHint metric={MARKET_SHARE} />
                </span>
              </TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {ranking.map((row) => {
              const mine = row.owner_player_id === playerId;
              const bank = banks.find((item) => item.id === row.bank_id);
              return (
                <TableRow key={row.bank_id ?? row.name} variant={mine ? "current" : "default"}>
                  <TableCell>
                    <span className="font-mono tabular-nums">{row.position}º</span>
                  </TableCell>
                  <TableCell wrap>
                    <span className="flex items-center gap-2">
                      {bank && <ExpansionEmblem expansion="bank" size="sm" />}
                      <b className="font-semibold">{row.name}</b>
                      {bank && (
                        <Badge variant="bank" size="sm">
                          {bank.ticker}
                        </Badge>
                      )}
                    </span>
                  </TableCell>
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
                  <TableCell numeric>{!bank || bank.basel === null ? "—" : BASEL.format(bank.basel)}</TableCell>
                  <TableCell numeric>{displayMoneyCompact(row.credit)}</TableCell>
                  <TableCell>
                    <span className="flex items-center gap-2.5">
                      <Progress
                        aria-label={`Fatia do crédito de ${row.name}`}
                        className="min-w-16 flex-1"
                        size="md"
                        color="var(--expansion-bank)"
                        value={largest > 0 ? (Number(row.share) / largest) * 100 : 0}
                      />
                      <span className="w-14 text-right font-mono tabular-nums">{MARKET_SHARE.format(row.share)}</span>
                    </span>
                  </TableCell>
                </TableRow>
              );
            })}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  );
}
