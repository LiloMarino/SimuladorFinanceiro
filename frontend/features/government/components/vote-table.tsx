import { Bot, Handshake } from "lucide-react";
import { MetricLabel } from "@/shared/components/metric-hint";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { DEFIANCE } from "../lib/government-metrics";
import { causeLabel, rangeLabel, type BlocVote, type Vote } from "../lib/house";
import { OrientationBadge } from "./orientation-badge";
import { PartyMark } from "@/shared/components/party-mark";
import { partyColor } from "@/shared/lib/party-colors";

type VoteTableProps = {
  vote: Vote;
  /** O que a votação decide, na frase da causa: "a medida" */
  subject: string;
  /** A bancada de quem vê, destacada na tabela */
  mineKey?: number | undefined;
};

/** A tabela das bancadas: a orientação e o Sim previsto antes da votação, o resultado depois dela. */
export function VoteTable({ vote, subject, mineKey }: VoteTableProps) {
  const voted = vote.yes !== null;
  const defectors = vote.blocs.reduce((sum, bloc) => sum + bloc.expected_defectors, 0);
  const rows = [...vote.blocs].sort((a, b) => b.seats - a.seats || a.key - b.key);

  return (
    <Table className="table-fixed">
      <TableHeader>
        <TableRow>
          <TableHead className="w-24">Bancada</TableHead>
          {voted ? (
            <>
              <TableHead>Orientou</TableHead>
              <TableHead numeric>Sim</TableHead>
              <TableHead numeric>Não</TableHead>
              <TableHead className="whitespace-normal">Contra a orientação</TableHead>
            </>
          ) : (
            <>
              <TableHead>Orientação · quem orientou</TableHead>
              <TableHead>
                <MetricLabel metric={DEFIANCE} />
              </TableHead>
              <TableHead numeric className="w-20">
                Placar
              </TableHead>
            </>
          )}
        </TableRow>
      </TableHeader>
      <TableBody>
        {rows.map((bloc) => (
          <TableRow key={bloc.key} variant={bloc.key === mineKey ? "current" : "default"}>
            <TableCell>
              <span className="inline-flex items-center gap-2">
                <PartyMark abbr={bloc.abbr} color={partyColor(bloc)} />
                <span className="font-mono">{bloc.seats}</span>
              </span>
            </TableCell>
            {voted ? (
              <TableCell>
                <OrientationBadge yes={bloc.orientation} />
              </TableCell>
            ) : null}
            {voted ? <VotedCells bloc={bloc} /> : <OpenCells bloc={bloc} subject={subject} />}
          </TableRow>
        ))}
        <TableRow variant="group">
          <TableCell>
            <b>Total</b>
          </TableCell>
          {voted ? (
            <>
              <TableCell />
              <TableCell numeric>
                <b>{vote.yes}</b>
              </TableCell>
              <TableCell numeric>
                <b>{vote.no}</b>
              </TableCell>
              <TableCell>
                <b className="text-warning">{vote.defected}</b>
              </TableCell>
            </>
          ) : (
            <>
              <TableCell />
              <TableCell>
                <span className="text-xs text-muted-foreground">
                  {defectors === 0
                    ? "ninguém deve votar contra"
                    : `cerca de ${defectors} ${defectors === 1 ? "deve" : "devem"} votar contra`}
                </span>
              </TableCell>
              <TableCell numeric>
                <b className="text-success">{rangeLabel(vote.low, vote.high)}</b>
              </TableCell>
            </>
          )}
        </TableRow>
      </TableBody>
    </Table>
  );
}

function OpenCells({ bloc, subject }: { bloc: BlocVote; subject: string }) {
  // Sim provável da bancada: dos que devem desobedecer votando contra até nenhum
  const low = bloc.orientation ? bloc.seats - bloc.expected_defectors : 0;
  const high = bloc.orientation ? bloc.seats : bloc.expected_defectors;
  const why = causeLabel(bloc, subject);
  return (
    <>
      <TableCell className="whitespace-normal">
        <div className="grid justify-items-start gap-1">
          <OrientationBadge yes={bloc.orientation} />
          <span className="inline-flex items-center gap-1.5 text-xs text-muted-foreground">
            {bloc.by_deal ? (
              <>
                <Handshake className="size-3.5 text-primary" />
                Acordo com o governo
              </>
            ) : bloc.guided ? (
              "O líder"
            ) : (
              <>
                <Bot className="size-3.5" />
                {bloc.key < 0 ? "Computador, pelos valores dele" : "Orientação padrão"}
              </>
            )}
          </span>
        </div>
      </TableCell>
      <TableCell className="whitespace-normal">
        <b className="font-mono">{bloc.expected_defectors === 0 ? "0" : `cerca de ${bloc.expected_defectors}`}</b>
        {why && <div className="text-xs leading-4 text-muted-foreground">{why}</div>}
      </TableCell>
      <TableCell numeric>
        <b>{rangeLabel(low, high)}</b>
      </TableCell>
    </>
  );
}

function VotedCells({ bloc }: { bloc: BlocVote }) {
  return (
    <>
      <TableCell numeric>{bloc.yes}</TableCell>
      <TableCell numeric>{bloc.no}</TableCell>
      <TableCell>
        {bloc.defected ? (
          <b className="text-warning">{`${bloc.defected} votaram ${bloc.orientation ? "Não" : "Sim"}`}</b>
        ) : (
          <span className="text-faint-foreground">—</span>
        )}
      </TableCell>
    </>
  );
}
