import { Info } from "lucide-react";
import { MetricLabel } from "@/shared/components/metric-hint";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Popover, PopoverContent, PopoverTrigger } from "@/shared/components/ui/popover";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/shared/components/ui/table";
import { displayShortDate } from "@/shared/lib/utils/display";
import { BARRIER, DHONDT, REGION_SEATS } from "../lib/government-metrics";
import { bySeats, partySeats, seatChange, type House } from "../lib/house";
import { Badge } from "@/shared/components/ui/badge";
import { Hemicycle } from "./hemicycle";
import { PartyMark } from "@/shared/components/party-mark";
import { partyColor } from "@/shared/lib/party-colors";

const decimal = (value: number, digits: number) => value.toFixed(digits).replace(".", ",");

/** A casa eleita no 1º turno: o hemiciclo, os votos de cada partido, as cadeiras e a mudança desde a casa anterior. */
export function ElectedHouse({ house }: { house: House }) {
  const blocs = [...house.blocs].sort((a, b) => Number(b.votes) - Number(a.votes) || a.key - b.key);
  const out = blocs.filter((bloc) => house.below.includes(bloc.abbr));

  return (
    <div className="grid gap-2.5">
      <div className="flex items-center justify-between gap-3">
        <span className="text-sm font-medium">Congresso eleito · {house.seats} cadeiras</span>
        <DhondtHint house={house} />
      </div>
      <div className="grid justify-items-center gap-1.5">
        <Hemicycle
          seats={partySeats(house.blocs)}
          width={300}
          label={`Hemiciclo da casa eleita: ${blocs.map((bloc) => `${bloc.abbr} ${bloc.seats}`).join(", ")}`}
        />
        <span className="text-xs text-muted-foreground">
          A casa nova toma posse com o presidente
          {house.takes_office ? `, em ${displayShortDate(house.takes_office)}` : ""}. O 2º turno decide só a
          presidência: as cadeiras já estão definidas.
        </span>
      </div>
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Partido</TableHead>
            <TableHead numeric>Votos</TableHead>
            <TableHead numeric>Cadeiras</TableHead>
            <TableHead numeric>Antes</TableHead>
            <TableHead numeric>Mudança</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {blocs.map((bloc) => {
            const change = seatChange(bloc);
            return (
              <TableRow key={bloc.key} variant={bloc.is_mine ? "current" : "default"}>
                <TableCell>
                  <PartyMark abbr={bloc.abbr} color={partyColor(bloc)} />
                </TableCell>
                <TableCell numeric>{decimal(Number(bloc.votes), 1)}%</TableCell>
                <TableCell numeric>
                  <b>{bloc.seats}</b>
                </TableCell>
                <TableCell numeric>
                  <span className="text-muted-foreground">{bloc.previous_seats ?? "—"}</span>
                </TableCell>
                <TableCell numeric>
                  {change === null || change === "0" ? (
                    <span className="text-faint-foreground">{change === null ? "—" : "="}</span>
                  ) : (
                    <span className={change.startsWith("+") ? "text-success" : "text-destructive"}>{change}</span>
                  )}
                </TableCell>
              </TableRow>
            );
          })}
        </TableBody>
      </Table>
      {house.slates
        .filter((slate) => slate.keys.length > 1)
        .map((slate) => {
          const members = blocs.filter((bloc) => slate.keys.includes(bloc.key));
          return (
            <div key={slate.name} className="grid gap-1 rounded-lg border px-3 py-2 text-[13px]">
              <span className="flex items-center gap-2">
                <Badge variant="federation" size="sm">
                  {slate.name}
                </Badge>
                <span className="font-mono">{decimal(Number(slate.votes), 1)}%</span>
                <span className="text-muted-foreground">dos votos válidos somados · {slate.seats} cadeiras</span>
              </span>
              <span className="text-xs text-muted-foreground">
                A barreira e a divisão das cadeiras usaram a soma; depois, as cadeiras se repartiram entre{" "}
                {members.map((bloc) => `${bloc.abbr} (${bloc.seats})`).join(" e ")}.
              </span>
            </div>
          );
        })}
      {out.length > 0 && (
        <Alert variant="muted">
          <Info />
          <AlertTitle>{out.map((bloc) => bloc.abbr).join(", ")} fica fora da casa</AlertTitle>
          <AlertDescription>
            Teve menos de {Math.round(Number(house.barrier) * 100)}% dos votos válidos: quem não passa da barreira não
            elege ninguém, e as cadeiras dele vão para os outros partidos.
          </AlertDescription>
        </Alert>
      )}
    </div>
  );
}

/** "Como os votos viram cadeiras": a barreira, a divisão por 1, 2, 3 em cada região e a cadeira mais disputada. */
function DhondtHint({ house }: { house: House }) {
  // A casa sem regiões foi apurada no país inteiro, e a explicação é a da conta que a formou
  const byRegion = house.regions.length > 0;
  const contested = house.regions.find((region) => region.region === house.next_region);
  const last = Number(house.last_quotient);
  const next = Number(house.next_quotient);
  return (
    <Popover>
      <PopoverTrigger type="button">
        <span className="inline-flex items-center gap-1 text-xs font-medium text-info">
          {DHONDT.label}
          <Info className="size-3.5" />
        </span>
      </PopoverTrigger>
      <PopoverContent side="top" className="w-[30rem] max-w-[90vw]">
        <div className="grid gap-2.5 text-[13px]">
          <b>{DHONDT.label}</b>
          <ol className="grid list-decimal gap-1.5 pl-4">
            <li>
              <b>
                <MetricLabel metric={BARRIER} />:
              </b>{" "}
              quem tem menos de {Math.round(Number(house.barrier) * 100)}% dos votos válidos{byRegion && " do país"} não
              elege ninguém.
            </li>
            {byRegion ? (
              <>
                <li>{REGION_SEATS.definition}</li>
                <li>
                  Em cada região, os votos de cada partido são divididos por 1, 2, 3 e assim por diante, e as maiores
                  divisões levam as cadeiras de lá.
                </li>
              </>
            ) : (
              <>
                <li>Os votos de cada partido são divididos por 1, 2, 3 e assim por diante.</li>
                <li>As {house.seats} maiores divisões, de qualquer partido, levam uma cadeira cada.</li>
              </>
            )}
            {house.slates.some((slate) => slate.keys.length > 1) && (
              <li>
                Os dois partidos de uma federação entram como uma lista só: somam os votos e depois repartem as cadeiras
                entre si.
              </li>
            )}
          </ol>
          {byRegion ? <RegionSeatsTable house={house} /> : <CountryQuotientTable house={house} />}
          <span className="text-xs text-muted-foreground">
            {contested ? (
              <>
                A cadeira mais disputada foi no {contested.name}: a última que entrou lá custou {decimal(last, 2)}% dos
                votos válidos da região, e a primeira que ficou de fora chegou a {decimal(next, 2)}%. A distância entre
                as duas: {last - next < 0.01 ? "menos de 0,01" : decimal(last - next, 2)}{" "}
                {last - next >= 2 ? "pontos" : "ponto"}.
              </>
            ) : (
              <>
                A última cadeira valeu {decimal(last, 3)} votos por cadeira; a próxima, que ficou de fora, valeria{" "}
                {decimal(next, 3)}.
              </>
            )}
          </span>
        </div>
      </PopoverContent>
    </Popover>
  );
}

/** Quantas cadeiras cada região elege e quantas cada partido levou nela. */
function RegionSeatsTable({ house }: { house: House }) {
  const seated = bySeats(house.blocs).filter((bloc) => bloc.seats > 0);
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Região</TableHead>
          <TableHead numeric>Elege</TableHead>
          {seated.map((bloc) => (
            <TableHead key={bloc.key} numeric>
              {bloc.abbr}
            </TableHead>
          ))}
        </TableRow>
      </TableHeader>
      <TableBody>
        {house.regions.map((region) => (
          <TableRow key={region.region}>
            <TableCell className="whitespace-nowrap">{region.name}</TableCell>
            <TableCell numeric>
              <b>{region.seats}</b>
            </TableCell>
            {seated.map((bloc) => (
              <TableCell key={bloc.key} numeric>
                {bloc.region_seats[region.region] ?? 0}
              </TableCell>
            ))}
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}

/** A casa apurada no país inteiro: os votos de cada partido e o que a última cadeira dele valeu. */
function CountryQuotientTable({ house }: { house: House }) {
  const seated = house.blocs.filter((bloc) => bloc.seats > 0);
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Partido</TableHead>
          <TableHead numeric>÷1</TableHead>
          <TableHead numeric>÷2</TableHead>
          <TableHead numeric>última que entra</TableHead>
          <TableHead numeric>cad.</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {seated.map((bloc) => (
          <TableRow key={bloc.key}>
            <TableCell>{bloc.abbr}</TableCell>
            <TableCell numeric>{decimal(Number(bloc.votes), 1)}</TableCell>
            <TableCell numeric>{decimal(Number(bloc.votes) / 2, 1)}</TableCell>
            <TableCell numeric>
              ÷{bloc.seats} = {decimal(Number(bloc.votes) / bloc.seats, 3)}
            </TableCell>
            <TableCell numeric>
              <b>{bloc.seats}</b>
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}
