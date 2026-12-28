import type { ReactNode } from "react";
import { Link } from "react-router-dom";
import { FundMark } from "@/shared/components/fund-mark";
import { MetricHint, MetricLabel } from "@/shared/components/metric-hint";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { BASEL } from "@/shared/lib/bank-metrics";
import { displayMoneyCompact, displayMonthSlashYear, displayPercent } from "@/shared/lib/utils/display";
import type { BankRoom, Pending } from "@/types";
import { CDI_SHARE } from "../lib/bank-metrics";
import { BANK_STAGE, bankPendingCount, bankStage, TIGHT_BASEL } from "../lib/bank-room";

type Bank = BankRoom["banks"][number];

type BankRoomBlockProps = {
  title: string;
  /** Diz o que o bloco abre para o jogador */
  hint: ReactNode;
  tone: "bank" | "secondary";
  banks: Bank[];
  playerId: number;
  /** As pendências do jogador, de onde sai a contagem de decisões de cada banco */
  pending: Pending[];
};

/** Um bloco da lista da sala: o título com a contagem, a frase que explica o bloco e a tabela dos bancos. */
export function BankRoomBlock({ title, hint, tone, banks, playerId, pending }: BankRoomBlockProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <span className="flex items-center gap-2">
            {title}
            <Badge variant={tone} size="tag">
              {banks.length}
            </Badge>
          </span>
        </CardTitle>
        <CardDescription>{hint}</CardDescription>
      </CardHeader>
      <CardContent>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead className="w-[27%]">Banco</TableHead>
              <TableHead className="w-[19%]">Etapa</TableHead>
              <TableHead numeric className="w-[12%]">
                Emprestado
              </TableHead>
              <TableHead numeric className="w-[11%]">
                <MetricLabel metric={BASEL} />
              </TableHead>
              <TableHead numeric wrap className="w-[14%]">
                <span className="inline-flex items-center gap-1">
                  Paga no CDB diário
                  <MetricHint metric={CDI_SHARE} />
                </span>
              </TableHead>
              <TableHead numeric className="w-[9%]">
                Sua parte
              </TableHead>
              <TableHead />
            </TableRow>
          </TableHeader>
          <TableBody>
            {banks.map((bank) => (
              <BankRoomRow
                key={bank.id}
                bank={bank}
                mine={bank.owner_player_id === playerId}
                pendingCount={bankPendingCount(pending, bank.id)}
              />
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  );
}

/** O texto menor sob o nome: o ticker e o dono. */
function ownerLine(bank: Bank, mine: boolean): string {
  if (!mine) return `${bank.ticker} · de ${bank.owner}`;
  if (bank.frozen_until) {
    return `${bank.ticker} · no automático até o fim do mandato, em ${displayMonthSlashYear(bank.frozen_until)}`;
  }
  return `${bank.ticker} · você é o dono`;
}

type BankRoomRowProps = {
  bank: Bank;
  mine: boolean;
  /** As decisões pendentes do jogador neste banco */
  pendingCount: number;
};

function BankRoomRow({ bank, mine, pendingCount }: BankRoomRowProps) {
  const stage = bankStage(bank);
  const daily = bank.capture.DAILY_CDB;
  const share = Number(bank.viewer_share);
  const tight = bank.basel !== null && Number(bank.basel) < TIGHT_BASEL;

  return (
    <TableRow>
      {/* Banco */}
      <TableCell wrap>
        <Link to={`/banks/${bank.id}`} className="flex items-center gap-2.5 hover:text-primary">
          <FundMark name={bank.name} size="md" palette="bank" />
          <span className="grid min-w-0">
            <b className="line-clamp-4 font-semibold break-words">{bank.name}</b>
            <span className="text-xs text-muted-foreground">{ownerLine(bank, mine)}</span>
          </span>
        </Link>
      </TableCell>
      {/* Etapa */}
      <TableCell wrap>
        <div className="flex flex-wrap gap-1.5">
          <Badge variant={BANK_STAGE[stage].variant} size="tag">
            {BANK_STAGE[stage].label}
          </Badge>
          {tight && (
            <Badge variant="warning" size="tag">
              Basileia apertada
            </Badge>
          )}
          {pendingCount > 0 && (
            <Badge variant="warning" size="tag">
              {pendingCount} para decidir
            </Badge>
          )}
        </div>
      </TableCell>
      {/* Emprestado */}
      <TableCell numeric>{displayMoneyCompact(bank.credit)}</TableCell>
      {/* Basileia */}
      <TableCell numeric>{bank.basel === null ? "—" : BASEL.format(bank.basel)}</TableCell>
      {/* O que paga no CDB de liquidez diária */}
      <TableCell numeric>
        {daily?.enabled ? (
          <>
            {displayPercent(daily.rate, 1, { trim: true })}
            <span className="block font-sans text-xs text-muted-foreground">do CDI</span>
          </>
        ) : (
          "—"
        )}
      </TableCell>
      {/* Sua parte */}
      <TableCell numeric>{share > 0 ? displayPercent(share, 1) : "—"}</TableCell>
      {/* Ação */}
      <TableCell>
        <div className="flex justify-end">
          <Button
            size="sm"
            variant={mine ? "bank" : "outline"}
            nativeButton={false}
            render={<Link to={`/banks/${bank.id}`} />}
          >
            Abrir
          </Button>
        </div>
      </TableCell>
    </TableRow>
  );
}
