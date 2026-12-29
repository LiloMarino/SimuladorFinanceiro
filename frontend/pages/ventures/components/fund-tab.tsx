import { Lock, TriangleAlert } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { ClosedFundList } from "@/features/funds/components/closed-fund-list";
import { operates, roomLostFund, roomNetWorth, roomPendingCount, roomShareOf } from "@/features/funds/lib/fund-room";
import { MetricLabel } from "@/shared/components/metric-hint";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Card } from "@/shared/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { usePending } from "@/shared/hooks/queries/usePending";
import { MARKET_PRICE, NAV_PER_QUOTA, NET_WORTH } from "@/shared/lib/fund-metrics";
import { premium } from "@/shared/lib/fund-quota";
import { fundStage } from "@/shared/lib/fund-view";
import {
  displayDayMonth,
  displayMoney,
  displayMonthSlashYear,
  displayPercent,
  displayQuantity,
} from "@/shared/lib/utils/display";
import { venturePath } from "@/shared/lib/venture-kinds";
import type { FundRoomItem, Pending } from "@/types";
import { byEquity } from "../lib/by-equity";
import { NameCell, OpenCell, OpenHead, RankCell, RankHead } from "./room-cells";
import { RoomEmpty } from "./room-empty";

const STAGE = {
  closed: { label: "Fechada", variant: "secondary" },
  offer: { label: "Oferta aberta", variant: "info" },
  listed: { label: "Negociada", variant: "success" },
} as const;

/** Quem gere a gestora e o papel do jogador nela. */
function managerLine(fund: FundRoomItem, playerId: number): string {
  const mine = fund.manager_player_id === playerId;
  const parts: string[] = [];
  if (fund.manager_nickname) parts.push(mine ? `${fund.manager_nickname} (você)` : fund.manager_nickname);
  if (fund.i_comanage) parts.push("você é co-gestor");
  else if (mine && fund.comanager_nicknames.length > 0) parts.push(`com ${fund.comanager_nicknames.join(", ")}`);
  if (fund.frozen_until) {
    const state = fund.automatic ? "no automático" : "congelada";
    parts.push(`${state} até ${displayMonthSlashYear(fund.frozen_until)}`);
  }
  return parts.join(" · ");
}

function Sub({ children }: { children: React.ReactNode }) {
  return <span className="block font-sans text-xs font-normal text-muted-foreground">{children}</span>;
}

/** O preço e a nota sob ele: o ágio sobre o patrimônio por cota ou o preço fixo da oferta. */
function priceCell(fund: FundRoomItem, stage: ReturnType<typeof fundStage>) {
  if (stage === "offer" && fund.offer_price !== null) {
    return {
      value: displayMoney(fund.offer_price),
      note: fund.offer_ends_on ? `preço fixo até ${displayDayMonth(fund.offer_ends_on)}` : null,
    };
  }
  if (fund.price === null) return { value: "—", note: stage === "closed" ? "ainda não negocia" : null };
  if (fund.nav === null) return { value: displayMoney(fund.price), note: null };
  const gap = premium(Number(fund.price), Number(fund.nav));
  const note =
    gap === 0
      ? "no patrimônio por cota"
      : `${displayPercent(Math.abs(gap), 1)} ${gap > 0 ? "acima" : "abaixo"} do patrimônio`;
  return { value: displayMoney(fund.price), note };
}

type FundRowProps = { fund: FundRoomItem; position: number; playerId: number; pending: Pending[] };

function FundRow({ fund, position, playerId, pending }: FundRowProps) {
  const navigate = useNavigate();
  const stage = fundStage(fund);
  const netWorth = roomNetWorth(fund);
  const price = priceCell(fund, stage);
  const mine = Number(fund.my_quotas);
  const managed = operates(fund, playerId);
  const toDecide = managed ? roomPendingCount(pending, fund.id) : 0;

  return (
    <TableRow variant={managed ? "current" : "default"} onActivate={() => void navigate(venturePath("fund", fund.id))}>
      <RankCell position={position} />
      <NameCell kind="fund" name={fund.name} ticker={fund.ticker} subtitle={managerLine(fund, playerId)} />
      {/* Etapa */}
      <TableCell wrap>
        <div className="flex flex-wrap gap-1.5">
          <Badge variant={STAGE[stage].variant} size="tag">
            {STAGE[stage].label}
          </Badge>
          {toDecide > 0 && (
            <Badge variant="warning" size="tag">
              {toDecide} para decidir
            </Badge>
          )}
          {fund.leave_manager_player_id === playerId && (
            <Badge variant="note" size="tag">
              <Lock />
              Volta no fim do mandato
            </Badge>
          )}
        </div>
      </TableCell>
      {/* Patrimônio */}
      <TableCell numeric>
        {netWorth === null ? "—" : displayMoney(netWorth)}
        <Sub>{displayQuantity(fund.quotas)} cotas</Sub>
      </TableCell>
      {/* Patrimônio por cota */}
      <TableCell numeric>{fund.nav === null ? "—" : displayMoney(fund.nav)}</TableCell>
      {/* Preço no mercado */}
      <TableCell numeric>
        {price.value}
        {price.note && <Sub>{price.note}</Sub>}
      </TableCell>
      {/* Sua parte */}
      <TableCell numeric>
        {mine > 0 ? displayPercent(roomShareOf(fund), 1) : "—"}
        {mine > 0 && <Sub>{displayQuantity(fund.my_quotas)} cotas</Sub>}
      </TableCell>
      <OpenCell />
    </TableRow>
  );
}

/** A gestora que o jogador perdeu para a assembleia. */
function LostFundAlert({ fund }: { fund: FundRoomItem }) {
  return (
    <Alert variant="warning">
      <TriangleAlert />
      <AlertDescription>
        <b className="font-semibold">
          A assembleia da {fund.name} trocou o gestor
          {fund.manager_since ? ` em ${displayDayMonth(fund.manager_since)}` : ""}.
        </b>{" "}
        {Number(fund.my_quotas) > 0 && `Você segue com as suas ${displayQuantity(fund.my_quotas)} cotas, como cotista.`}
      </AlertDescription>
    </Alert>
  );
}

/** A aba Gestoras: as gestoras da sala do maior patrimônio para o menor, e as encerradas. */
export function FundTab({ funds, playerId }: { funds: FundRoomItem[]; playerId: number }) {
  const { data: pending = [] } = usePending();
  const lost = roomLostFund(funds, playerId);

  return (
    <div className="grid gap-5">
      {lost && <LostFundAlert fund={lost} />}

      {funds.length === 0 ? (
        <RoomEmpty title="Nenhuma gestora na sala" />
      ) : (
        <Card size="flush">
          <Table>
            <TableHeader>
              <TableRow>
                <RankHead />
                <TableHead>Nome</TableHead>
                <TableHead>Etapa</TableHead>
                <TableHead numeric>
                  <MetricLabel metric={NET_WORTH} />
                </TableHead>
                <TableHead numeric wrap>
                  <MetricLabel metric={NAV_PER_QUOTA} />
                </TableHead>
                <TableHead numeric wrap>
                  <MetricLabel metric={MARKET_PRICE} />
                </TableHead>
                <TableHead numeric>Sua parte</TableHead>
                <OpenHead />
              </TableRow>
            </TableHeader>
            <TableBody>
              {byEquity(funds, roomNetWorth).map((fund, index) => (
                <FundRow key={fund.id} fund={fund} position={index + 1} playerId={playerId} pending={pending} />
              ))}
            </TableBody>
          </Table>
        </Card>
      )}

      <ClosedFundList liveIds={funds.map((fund) => fund.id)} />
    </div>
  );
}
