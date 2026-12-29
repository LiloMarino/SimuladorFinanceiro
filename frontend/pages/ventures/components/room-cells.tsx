import { ChevronRight } from "lucide-react";
import type { ReactNode } from "react";
import { ExpansionEmblem } from "@/shared/components/expansion-emblem";
import { Badge } from "@/shared/components/ui/badge";
import { TableCell, TableHead } from "@/shared/components/ui/table";
import { VENTURE_KIND } from "@/shared/lib/venture-kinds";
import type { VentureKind } from "@/types";

export function RankHead() {
  return <TableHead className="w-12" aria-label="Posição" />;
}

export function RankCell({ position }: { position: number | null }) {
  return (
    <TableCell>
      <span className="font-mono text-muted-foreground tabular-nums">{position === null ? "—" : `${position}º`}</span>
    </TableCell>
  );
}

type NameCellProps = {
  kind: VentureKind;
  name: string;
  ticker: string;
  /** Quem comanda, e o que mais o jogador precisa saber sobre isso */
  subtitle: ReactNode;
};

export function NameCell({ kind, name, ticker, subtitle }: NameCellProps) {
  return (
    <TableCell wrap>
      <span className="flex items-center gap-2.5">
        <ExpansionEmblem expansion={VENTURE_KIND[kind].expansion} size="md" />
        <span className="grid min-w-0 gap-0.5">
          <span className="flex flex-wrap items-center gap-x-2 gap-y-0.5">
            <b className="line-clamp-4 font-semibold break-words">{name}</b>
            <Badge variant={kind} size="sm">
              {ticker}
            </Badge>
          </span>
          <span className="text-xs font-normal text-muted-foreground">{subtitle}</span>
        </span>
      </span>
    </TableCell>
  );
}

export function OpenHead() {
  return <TableHead trailing aria-label="Abrir" />;
}

export function OpenCell() {
  return (
    <TableCell trailing>
      <ChevronRight className="size-4 text-muted-foreground" aria-hidden />
    </TableCell>
  );
}
