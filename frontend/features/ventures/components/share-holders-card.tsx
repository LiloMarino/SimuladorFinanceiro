import { PlayerAvatar } from "@/shared/components/player-avatar";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import { holderRole, type VentureShares } from "../lib/share-rules";

type ShareHoldersCardProps = {
  shares: VentureShares;
  /** O jogador que a lista marca como "você"; sem ele, nenhuma linha é marcada */
  currentPlayerId?: number;
};

/** Quem tem ações do banco ou da empresa e quanto. */
export function ShareHoldersCard({ shares, currentPlayerId }: ShareHoldersCardProps) {
  return (
    <Card className="min-w-0">
      <CardHeader>
        <CardTitle>Acionistas</CardTitle>
      </CardHeader>
      <CardContent>
        <Table density="compact">
          <TableHeader>
            <TableRow>
              <TableHead>Quem</TableHead>
              <TableHead>Papel</TableHead>
              <TableHead numeric>Ações</TableHead>
              <TableHead numeric>Parte</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {shares.holders.map((holder) => (
              <TableRow
                key={`${holder.kind}-${holder.player_id ?? holder.nickname}`}
                {...(holder.player_id === currentPlayerId ? { variant: "current" as const } : {})}
              >
                <TableCell>
                  <span className="flex items-center gap-2">
                    <PlayerAvatar
                      nickname={holder.nickname}
                      bot={holder.kind === "bot"}
                      {...(holder.color ? { color: holder.color } : {})}
                      size="sm"
                    />
                    {holder.nickname}
                    {holder.player_id === currentPlayerId && " (você)"}
                  </span>
                </TableCell>
                <TableCell>{holderRole(holder, shares.owner_player_id)}</TableCell>
                <TableCell numeric>{displayQuantity(holder.quotas)}</TableCell>
                <TableCell numeric>{displayPercent(holder.share, 1)}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  );
}
