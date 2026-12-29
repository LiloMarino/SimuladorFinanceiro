import { TriangleAlert } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { BankRanking } from "@/features/banks/components/bank-ranking";
import { BrokenBanks } from "@/features/banks/components/broken-banks";
import { BREAK_REASON_LABEL } from "@/features/banks/lib/bank-labels";
import { CDI_SHARE } from "@/features/banks/lib/bank-metrics";
import { BANK_STAGE, bankPendingCount, bankStage, TIGHT_BASEL } from "@/features/banks/lib/bank-room";
import { MetricHint, MetricLabel } from "@/shared/components/metric-hint";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Card } from "@/shared/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { usePending } from "@/shared/hooks/queries/usePending";
import { BASEL } from "@/shared/lib/bank-metrics";
import { displayIsoDate, displayMoneyCompact, displayMonthSlashYear, displayPercent } from "@/shared/lib/utils/display";
import { venturePath } from "@/shared/lib/venture-kinds";
import type { BankRoom, Pending } from "@/types";
import { byEquity } from "../lib/by-equity";
import { NameCell, OpenCell, OpenHead, RankCell, RankHead } from "./room-cells";
import { RoomEmpty } from "./room-empty";

type Bank = BankRoom["banks"][number];

/** Quem é o dono; no banco do jogador na presidência, até quando ele roda no automático. */
function ownerLine(bank: Bank, mine: boolean): string {
  if (!mine) return bank.owner;
  if (bank.frozen_until) {
    return `${bank.owner} (você) · no automático até ${displayMonthSlashYear(bank.frozen_until)}`;
  }
  return `${bank.owner} (você)`;
}

type BankRowProps = { bank: Bank; position: number; mine: boolean; pending: Pending[] };

function BankRow({ bank, position, mine, pending }: BankRowProps) {
  const navigate = useNavigate();
  const stage = bankStage(bank);
  const daily = bank.capture.DAILY_CDB;
  const share = Number(bank.viewer_share);
  const tight = bank.basel !== null && Number(bank.basel) < TIGHT_BASEL;
  const toDecide = bankPendingCount(pending, bank.id);

  return (
    <TableRow variant={mine ? "current" : "default"} onActivate={() => void navigate(venturePath("bank", bank.id))}>
      <RankCell position={position} />
      <NameCell kind="bank" name={bank.name} ticker={bank.ticker} subtitle={ownerLine(bank, mine)} />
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
          {toDecide > 0 && (
            <Badge variant="warning" size="tag">
              {toDecide} para decidir
            </Badge>
          )}
        </div>
      </TableCell>
      <TableCell numeric>{displayMoneyCompact(bank.equity)}</TableCell>
      <TableCell numeric>{displayMoneyCompact(bank.credit)}</TableCell>
      <TableCell numeric>{bank.basel === null ? "—" : BASEL.format(bank.basel)}</TableCell>
      {/* O que paga no CDB de liquidez diária */}
      <TableCell numeric>
        {daily?.enabled ? (
          <>
            {displayPercent(daily.rate, 1, { trim: true })}
            <span className="block font-sans text-xs font-normal text-muted-foreground">do CDI</span>
          </>
        ) : (
          "—"
        )}
      </TableCell>
      <TableCell numeric>{share > 0 ? displayPercent(share, 1) : "—"}</TableCell>
      <OpenCell />
    </TableRow>
  );
}

type BankTabProps = {
  room: BankRoom;
  playerId: number;
  /** O nome do banco do jogador que acabou de sair da sala */
  gone?: string | undefined;
};

/** A aba Bancos: os bancos de jogador do maior patrimônio para o menor, os quebrados e o ranking de crédito. */
export function BankTab({ room, playerId, gone }: BankTabProps) {
  const { data: pending = [] } = usePending();
  const broke = room.broken.find((bank) => bank.name === gone);

  return (
    <div className="grid gap-5">
      {/* O banco do jogador que quebrou */}
      {gone && (
        <Alert variant="warning">
          <TriangleAlert />
          <AlertDescription>
            <b className="font-semibold">O banco {gone} quebrou e saiu da sala.</b>
            {broke &&
              ` ${BREAK_REASON_LABEL[broke.reason]}. Quem aplicou nele recebe a partir de ${displayIsoDate(broke.payday)}; o seu capital no banco foi perdido.`}
          </AlertDescription>
        </Alert>
      )}

      {room.banks.length === 0 ? (
        <RoomEmpty title="Nenhum banco na sala" />
      ) : (
        <Card size="flush">
          <Table>
            <TableHeader>
              <TableRow>
                <RankHead />
                <TableHead>Nome</TableHead>
                <TableHead>Etapa</TableHead>
                <TableHead numeric>Patrimônio</TableHead>
                <TableHead numeric>Emprestado</TableHead>
                <TableHead numeric>
                  <MetricLabel metric={BASEL} />
                </TableHead>
                <TableHead numeric wrap>
                  <span className="inline-flex items-center gap-1">
                    Paga no CDB diário
                    <MetricHint metric={CDI_SHARE} />
                  </span>
                </TableHead>
                <TableHead numeric>Sua parte</TableHead>
                <OpenHead />
              </TableRow>
            </TableHeader>
            <TableBody>
              {byEquity(room.banks, (bank) => Number(bank.equity)).map((bank, index) => (
                <BankRow
                  key={bank.id}
                  bank={bank}
                  position={index + 1}
                  mine={bank.owner_player_id === playerId}
                  pending={pending}
                />
              ))}
            </TableBody>
          </Table>
        </Card>
      )}

      {room.broken.length > 0 && <BrokenBanks broken={room.broken} playerId={playerId} />}

      <BankRanking ranking={room.ranking} banks={room.banks} playerId={playerId} />
    </div>
  );
}
