import { Plus, TriangleAlert, Vault } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import { MetricHint } from "@/shared/components/metric-hint";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Empty, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from "@/shared/components/ui/empty";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { BASEL } from "@/shared/lib/bank-metrics";
import { displayIsoDate, displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { BankRoom } from "@/types";
import { BREAK_REASON_LABEL, PRODUCT_LABEL } from "../lib/bank-labels";
import { CDI_SHARE } from "../lib/bank-metrics";

type Bank = BankRoom["banks"][number];

type BankRoomListProps = {
  room: BankRoom;
  playerId: number;
  /** O nome do banco do jogador que acabou de sair da sala */
  gone?: string | undefined;
};

/** O que cada título à venda do banco paga. */
function Offers({ capture }: { capture: Bank["capture"] }) {
  const selling = Object.entries(capture).filter(([, offer]) => offer.enabled);
  if (selling.length === 0) return <span className="text-muted-foreground">Não está captando</span>;

  return (
    <span className="flex flex-wrap gap-1.5">
      {selling.map(([product, offer]) => (
        <Badge key={product} variant="secondary">
          {PRODUCT_LABEL[product as keyof typeof PRODUCT_LABEL]}: {displayPercent(offer.rate, 1, { trim: true })} do CDI
        </Badge>
      ))}
    </span>
  );
}

/** Os bancos da sala; quem não tem banco vê o botão de fundar ou até quando espera para fundar outro. */
export function BankRoomList({ room, playerId, gone }: BankRoomListProps) {
  const navigate = useNavigate();
  const own = room.banks.filter((bank) => bank.owner_player_id === playerId);
  const banks = [...own, ...room.banks.filter((bank) => bank.owner_player_id !== playerId)];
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
          <p className="text-[13px] text-muted-foreground">
            Os títulos que cada banco vende aparecem na{" "}
            <Link className="font-semibold text-primary" to="/fixed-income">
              Renda fixa
            </Link>
            .
          </p>
        </div>
        {banks.length > 0 && found}
        {banks.length > 0 && wait}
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

      {banks.length === 0 ? (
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
        <Card size="flush">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Banco</TableHead>
                <TableHead>Dono</TableHead>
                <TableHead numeric>
                  <span className="inline-flex items-center gap-1">
                    {BASEL.label}
                    <MetricHint metric={BASEL} />
                  </span>
                </TableHead>
                <TableHead numeric>Crédito dado</TableHead>
                <TableHead>
                  <span className="inline-flex items-center gap-1">
                    O que paga a quem aplica
                    <MetricHint metric={CDI_SHARE} />
                  </span>
                </TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {banks.map((bank) => {
                const mine = bank.owner_player_id === playerId;
                return (
                  <TableRow
                    key={bank.id}
                    variant={mine ? "current" : "default"}
                    onActivate={() => void navigate(`/banks/${bank.id}`)}
                  >
                    <TableCell wrap>
                      <span className="flex flex-wrap items-center gap-2">
                        {bank.name}
                        <Badge variant="bank" size="sm">
                          {bank.ticker}
                        </Badge>
                        <span className="text-xs text-muted-foreground">
                          {mine ? "abrir o painel" : "ver as ações"}
                        </span>
                      </span>
                    </TableCell>
                    <TableCell>{mine ? `${bank.owner} (você)` : bank.owner}</TableCell>
                    <TableCell numeric>{bank.basel === null ? "sem crédito" : BASEL.format(bank.basel)}</TableCell>
                    <TableCell numeric>{displayMoney(bank.credit)}</TableCell>
                    <TableCell wrap>
                      <Offers capture={bank.capture} />
                    </TableCell>
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
        </Card>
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
