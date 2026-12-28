import { Plus, TriangleAlert, Vault } from "lucide-react";
import { Link } from "react-router-dom";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Empty, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from "@/shared/components/ui/empty";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { usePending } from "@/shared/hooks/queries/usePending";
import { displayIsoDate, displayMoneyWhole } from "@/shared/lib/utils/display";
import type { BankRoom } from "@/types";
import { BREAK_REASON_LABEL } from "../lib/bank-labels";
import { bankBlocks, roomTotalCredit } from "../lib/bank-room";
import { BankRoomBlock } from "./bank-room-block";

type BankRoomListProps = {
  room: BankRoom;
  playerId: number;
  /** O nome do banco do jogador que acabou de sair da sala */
  gone?: string | undefined;
};

/** A sala em dois blocos, o banco do jogador e os outros; quem não tem banco vê o botão de fundar ou até quando espera. */
export function BankRoomList({ room, playerId, gone }: BankRoomListProps) {
  const { data: pending = [] } = usePending();
  const { own, others } = bankBlocks(room.banks, playerId);
  const count = room.banks.length;
  const canFound = own.length === 0 && room.blocked_until === null;
  const found = canFound && (
    <Button variant="bank" nativeButton={false} render={<Link to="/banks/new" />}>
      <Plus />
      Fundar meu banco
    </Button>
  );
  const broke = room.broken.find((bank) => bank.name === gone);
  const wait = own.length === 0 && room.blocked_until && (
    <p className="text-[13px] text-muted-foreground">
      Você poderá fundar outro banco depois de {displayIsoDate(room.blocked_until)}.
    </p>
  );

  return (
    <>
      {/* Cabeçalho */}
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div className="grid gap-1">
          <h1 className="text-2xl font-bold">Bancos da sala</h1>
          {count > 0 && (
            <p className="text-[13px] text-muted-foreground">
              {count === 1 ? "1 banco" : `${count} bancos`} · {displayMoneyWhole(roomTotalCredit(room.banks))}{" "}
              emprestados
            </p>
          )}
        </div>
        {count > 0 && found}
        {count > 0 && wait}
      </header>

      {/* O banco do jogador que quebrou */}
      {gone && (
        <Alert variant="warning">
          <TriangleAlert />
          <AlertDescription>
            <b className="font-semibold">O banco {gone} quebrou e saiu da sala.</b>
            {broke &&
              ` ${BREAK_REASON_LABEL[broke.reason]}. Quem aplicou nele recebe a partir de ${displayIsoDate(broke.payday)}; o seu capital no banco foi perdido.`}
            {room.blocked_until && ` Você poderá fundar outro depois de ${displayIsoDate(room.blocked_until)}.`}
          </AlertDescription>
        </Alert>
      )}

      {count === 0 ? (
        <Empty variant="dashed">
          <EmptyHeader>
            <EmptyMedia>
              <Vault />
            </EmptyMedia>
            <EmptyTitle>Nenhum banco na sala agora</EmptyTitle>
            <EmptyDescription>
              Um banco pega dinheiro de quem quer aplicar, vendendo CDB, LCI e LCA, e empresta ao público cobrando um
              juro maior. O dono vive da diferença e perde quando quem tomou emprestado não paga.
            </EmptyDescription>
          </EmptyHeader>
          {found}
          {wait}
        </Empty>
      ) : (
        <>
          {/* Seu banco */}
          {own.length > 0 && (
            <BankRoomBlock
              title="Seu banco"
              hint="Abrir leva à tela de gestão, com as abas do banco."
              tone="bank"
              banks={own}
              playerId={playerId}
              pending={pending}
            />
          )}

          {/* Outros da sala */}
          {others.length > 0 && (
            <BankRoomBlock
              title={own.length > 0 ? "Outros da sala" : "Da sala"}
              hint={
                <>
                  Você aplica neles pela{" "}
                  <Link className="font-semibold text-primary" to="/fixed-income">
                    Renda fixa
                  </Link>{" "}
                  e, quando abrem o capital, compra ações na Renda variável.
                </>
              }
              tone="secondary"
              banks={others}
              playerId={playerId}
              pending={pending}
            />
          )}
        </>
      )}

      {/* Bancos quebrados à espera do pagamento */}
      {room.broken.length > 0 && <BrokenBanks broken={room.broken} playerId={playerId} />}
    </>
  );
}

function BrokenBanks({ broken, playerId }: { broken: BankRoom["broken"]; playerId: number }) {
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
