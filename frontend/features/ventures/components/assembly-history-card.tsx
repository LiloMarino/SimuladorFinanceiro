import { Badge } from "@/shared/components/ui/badge";
import { Card, CardTitle } from "@/shared/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { displayIsoDate, displayNumericDayMonth } from "@/shared/lib/utils/display";

export type AssemblyHistoryRow = {
  id: number;
  title: string;
  convener: string;
  startedOn: string;
  closedOn: string;
  approved: boolean;
  /** Por que a votação não valeu, quando há o que dizer além do placar */
  note: string | null;
  score: string;
};

/** "22/03 a 28/03/2018"; na virada do ano, o ano vai nas duas pontas. */
function periodLabel({ startedOn, closedOn }: AssemblyHistoryRow) {
  const sameYear = startedOn.slice(0, 4) === closedOn.slice(0, 4);
  const start = sameYear ? displayNumericDayMonth(startedOn) : displayIsoDate(startedOn);
  return `${start} a ${displayIsoDate(closedOn)}`;
}

/** As votações concluídas, da mais recente para a mais antiga. */
export function AssemblyHistoryCard({ rows }: { rows: AssemblyHistoryRow[] }) {
  return (
    <Card size="flush">
      {/* Cabeçalho */}
      <div className="px-5 pt-4 pb-3">
        <CardTitle>Votações anteriores</CardTitle>
      </div>
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Pauta</TableHead>
            <TableHead>Convocada por</TableHead>
            <TableHead>Período</TableHead>
            <TableHead>Resultado</TableHead>
            <TableHead>Placar</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {rows.map((row) => (
            <TableRow key={row.id}>
              <TableCell>{row.title}</TableCell>
              <TableCell>{row.convener}</TableCell>
              <TableCell>{periodLabel(row)}</TableCell>
              <TableCell>
                <Badge variant={row.approved ? "success" : "destructive"} size="tag">
                  {row.approved ? "Aprovada" : "Rejeitada"}
                </Badge>
                {row.note !== null && <p className="mt-1 text-xs text-muted-foreground">{row.note}</p>}
              </TableCell>
              <TableCell>{row.score}</TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </Card>
  );
}
