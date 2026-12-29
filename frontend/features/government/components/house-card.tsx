import { Info } from "lucide-react";
import { useState } from "react";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Badge } from "@/shared/components/ui/badge";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent } from "@/shared/components/ui/card";
import { MetricHint, MetricLabel } from "@/shared/components/metric-hint";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { displayDayMonth } from "@/shared/lib/utils/display";
import { DEFECTION_RATE, REGION_SEATS, WITH_GOVERNMENT } from "../lib/government-metrics";
import { bySeats, followsPartner, partySeats, seatChange, shareOfVotes, type House } from "../lib/house";
import { ElectedHouseDialog } from "./elected-house-dialog";
import { Hemicycle } from "./hemicycle";
import { PartyMark } from "@/shared/components/party-mark";
import { partyColor } from "@/shared/lib/party-colors";

type HouseCardProps = { house: House };

/** O plenário: o hemiciclo por partido e a tabela das bancadas, com o histórico de votos de cada uma. */
export function HouseCard({ house }: HouseCardProps) {
  const [showElection, setShowElection] = useState(false);
  const blocs = bySeats(house.blocs);
  const computerOnly = house.elected === null;

  return (
    <Card>
      <CardContent>
        <div className="grid min-w-0 content-start gap-3.5">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 className="inline-flex items-center gap-1.5 text-[15px] font-semibold">
              Congresso · {house.seats} cadeiras
              <MetricHint metric={REGION_SEATS} />
            </h2>
            <div className="flex flex-wrap items-center gap-2">
              {!computerOnly && (
                <Button variant="link" size="sm" onClick={() => setShowElection(true)}>
                  Como a casa foi eleita ›
                </Button>
              )}
              <Badge variant="secondary">
                {house.majority} votos aprovam uma medida · {house.impeachment_votes} derrubam o presidente
              </Badge>
            </div>
          </div>

          {computerOnly && (
            <Alert variant="info">
              <Info />
              <AlertTitle>A casa ainda é do computador</AlertTitle>
              <AlertDescription>
                Até a primeira eleição, as {house.seats} cadeiras ficam com os três partidos do computador, divididas
                pelo eleitorado de partida.
              </AlertDescription>
            </Alert>
          )}

          <div className="grid gap-5 lg:grid-cols-[420px_minmax(0,1fr)]">
            <div className="grid content-start justify-items-center gap-2.5">
              <Hemicycle
                seats={partySeats(house.blocs)}
                marks={[
                  { at: house.majority, label: `${house.majority}` },
                  { at: house.impeachment_votes, label: `${house.impeachment_votes}` },
                ]}
                label={`Hemiciclo da casa: ${blocs.map((bloc) => `${bloc.abbr} ${bloc.seats}`).join(", ")}`}
              />
              <div className="flex flex-wrap justify-center gap-x-3.5 gap-y-1.5 text-xs text-muted-foreground">
                {blocs.map((bloc) => (
                  <span key={bloc.key} className="inline-flex items-center gap-1.5">
                    <i className="inline-block size-2.5 rounded-full" style={{ backgroundColor: partyColor(bloc) }} />
                    {bloc.abbr} {bloc.seats}
                  </span>
                ))}
              </div>
              {house.federations.map((federation) => {
                const members = blocs.filter((bloc) => bloc.federation_id === federation.id);
                return (
                  <span key={federation.id} className="flex flex-wrap items-center justify-center gap-1.5 text-xs">
                    <Badge variant="federation" size="sm">
                      {federation.name}
                    </Badge>
                    <span className="text-muted-foreground">
                      {members.map((bloc) => `${bloc.abbr} ${bloc.seats}`).join(" + ")} ={" "}
                      {members.reduce((sum, bloc) => sum + bloc.seats, 0)} cadeiras numa lista só
                    </span>
                  </span>
                );
              })}
              {house.elected && (
                <span className="text-xs text-muted-foreground">
                  Eleita em {displayDayMonth(house.elected)}
                  {house.takes_office ? ` · posse em ${displayDayMonth(house.takes_office)}` : ""}
                </span>
              )}
            </div>

            <div className="min-w-0">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Bancada</TableHead>
                    <TableHead numeric>Cadeiras</TableHead>
                    <TableHead numeric>Mudança</TableHead>
                    <TableHead>
                      <MetricLabel metric={WITH_GOVERNMENT} />
                    </TableHead>
                    <TableHead>
                      <MetricLabel metric={DEFECTION_RATE} />
                    </TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {blocs.map((bloc) => (
                    <TableRow key={bloc.key} variant={bloc.is_mine ? "current" : "default"}>
                      <TableCell>
                        <span className="flex min-w-0 items-center gap-2">
                          <PartyMark abbr={bloc.abbr} color={partyColor(bloc)} />
                          <span className="truncate text-[13px]" title={bloc.name}>
                            {bloc.is_computer ? "computador" : bloc.name}
                          </span>
                          {bloc.governing && (
                            <Badge variant="info" size="sm">
                              Governo
                            </Badge>
                          )}
                          {followsPartner(bloc) && (
                            <span className="text-xs text-muted-foreground">
                              segue o {house.blocs.find((other) => other.party_id === bloc.orienting_party_id)?.abbr}
                            </span>
                          )}
                        </span>
                      </TableCell>
                      <TableCell numeric>
                        <b>{bloc.seats}</b>
                      </TableCell>
                      <TableCell numeric>
                        <ChangeCell bloc={bloc} />
                      </TableCell>
                      <TableCell>
                        <span className="text-[13px]">{shareOfVotes(bloc.yes_share, bloc.votes_cast)}</span>
                      </TableCell>
                      <TableCell>
                        <span className="text-[13px]">{shareOfVotes(bloc.defection_share, bloc.votes_cast)}</span>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
              {house.below.length > 0 && (
                <p className="mt-2.5 rounded-lg bg-subtle px-2.5 py-2 text-xs leading-normal text-muted-foreground">
                  {house.below.join(", ")} ficou abaixo da barreira de {Math.round(Number(house.barrier) * 100)}% e não
                  elegeu deputados.
                </p>
              )}
            </div>
          </div>
        </div>
      </CardContent>
      {!computerOnly && <ElectedHouseDialog open={showElection} onOpenChange={setShowElection} house={house} />}
    </Card>
  );
}

function ChangeCell({ bloc }: { bloc: House["blocs"][number] }) {
  const change = seatChange(bloc);
  if (change === null) return <span className="text-faint-foreground">—</span>;
  if (change === "0") return <span className="text-faint-foreground">=</span>;
  return <span className={change.startsWith("+") ? "text-success" : "text-destructive"}>{change}</span>;
}
