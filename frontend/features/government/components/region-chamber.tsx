import { MetricLabel } from "@/shared/components/metric-hint";
import { PartyMark } from "@/shared/components/party-mark";
import { displayShortDate } from "@/shared/lib/utils/display";
import type { ElectionMap, MapPlace } from "@/types";
import { REGION_SEATS } from "../lib/government-metrics";
import { SEAT_TOTAL } from "../lib/house";

type RegionChamberProps = {
  seats: number;
  blocs: MapPlace["blocs"];
  elected: ElectionMap["house_elected"];
};

/** As cadeiras da região na Câmara e quantas cada partido tem nela. */
export function RegionChamber({ seats, blocs, elected }: RegionChamberProps) {
  return (
    <div className="grid gap-2">
      <div className="flex items-center justify-between gap-2 text-[13px]">
        <span className="font-semibold">
          <MetricLabel metric={REGION_SEATS} />
        </span>
        <span className="text-muted-foreground">
          <b className="font-mono text-foreground">{seats}</b> de {SEAT_TOTAL}
        </span>
      </div>
      {blocs.length > 0 && (
        <ul className="flex flex-wrap gap-x-4 gap-y-1.5">
          {blocs.map((bloc) => (
            <li key={bloc.abbr} className="inline-flex items-center gap-1.5">
              <PartyMark abbr={bloc.abbr} color={bloc.color} size="sm" />
              <b className="font-mono text-[13px]">{bloc.seats}</b>
            </li>
          ))}
        </ul>
      )}
      <span className="text-xs text-muted-foreground">
        {blocs.length === 0
          ? "A Câmara de hoje foi eleita no país inteiro: a divisão por região começa na próxima eleição."
          : elected
            ? `Eleitos em ${displayShortDate(elected)}.`
            : "Antes da 1ª eleição, as cadeiras são dos partidos do computador."}
      </span>
    </div>
  );
}
