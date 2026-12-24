import { useSyncExternalStore } from "react";
import { RefreshCw } from "lucide-react";
import { PartyMark } from "@/shared/components/party-mark";
import { Button } from "@/shared/components/ui/button";
import { Skeleton } from "@/shared/components/ui/skeleton";
import type { ElectionMap, ElectionRound } from "@/types";
import { STATE_PATHS } from "../../lib/brazil-geometry";
import { lensView } from "../../lib/map-fills";
import { DEFAULT_GROUP, partyOf, placesOf, statesWon } from "../../lib/map-lenses";
import { mapLink } from "../../lib/map-url";
import { BrazilMap } from "../brazil-map";
import { EditionLink, EditionSection } from "./edition-section";

// Na janela baixa (a variante `short` do CSS) o mapa encolhe para a edição caber sem rolar
const SHORT_WINDOW = "(max-height: 800px)";

const subscribe = (onChange: () => void) => {
  const media = window.matchMedia(SHORT_WINDOW);
  media.addEventListener("change", onChange);
  return () => media.removeEventListener("change", onChange);
};

const EMPTY_PLACES = Object.keys(STATE_PATHS).map((code) => ({ code, name: code }));

type EditionMapProps = {
  result: ElectionRound;
  /** O mapa com a apuração deste turno; nulo enquanto ela não chega */
  map: ElectionMap | null;
  loading: boolean;
  onRetry: () => void;
  onClose: () => void;
};

/** Quem venceu em cada estado. A silhueta e o aviso de falha ocupam o lugar do mapa. */
export function EditionMap({ result, map, loading, onRetry, onClose }: EditionMapProps) {
  const short = useSyncExternalStore(subscribe, () => window.matchMedia(SHORT_WINDOW).matches);
  const width = short ? 236 : 268;
  const failed = !map && !loading;

  return (
    <EditionSection
      title="Quem venceu em cada estado"
      action={
        failed ? null : (
          <EditionLink
            to={mapLink("leads", "state", { year: result.election_year, point: result.date })}
            onClose={onClose}
          >
            Abrir no Mapa
          </EditionLink>
        )
      }
    >
      {map ? (
        <Winners map={map} width={width} />
      ) : loading ? (
        <div className="grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4">
          <BrazilMap
            division="state"
            places={EMPTY_PLACES}
            fills={{}}
            width={width}
            interactive={false}
            className="animate-pulse"
          />
          <div className="grid gap-2">
            <Skeleton className="h-5 w-24" />
            <Skeleton className="h-5 w-24" />
          </div>
        </div>
      ) : (
        <div
          className="grid content-center justify-items-center gap-1.5 rounded-[10px] border border-dashed border-input text-center"
          style={{ height: Math.round(width * 1.04) }}
        >
          <span className="text-[13px] font-semibold">O mapa não carregou</span>
          <span className="text-xs text-muted-foreground">O placar está completo.</span>
          <Button variant="outline" size="sm" onClick={onRetry}>
            <RefreshCw />
            Tentar de novo
          </Button>
        </div>
      )}
    </EditionSection>
  );
}

function Winners({ map, width }: { map: ElectionMap; width: number }) {
  // O resultado do turno sem a pesquisa de hoje: "Quem lidera" é "Quem venceu"
  const view = lensView({ ...map, poll: null }, "state", "leads", undefined, DEFAULT_GROUP);
  const ranking = [...statesWon(map).entries()]
    .flatMap(([partyId, count]) => {
      const party = partyOf(map, partyId);
      return party ? [{ party, count }] : [];
    })
    .sort((a, b) => b.count - a.count);

  return (
    <div className="grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4">
      <BrazilMap
        division="state"
        places={placesOf(map, "state")}
        fills={view.fills}
        width={width}
        interactive={false}
        labels
      />
      <ul className="grid gap-2 text-[13px]">
        {ranking.map(({ party, count }) => (
          <li key={party.id} className="flex items-center gap-2">
            <PartyMark abbr={party.abbr} color={party.color} />
            <span>
              <b className="font-mono">{count}</b> {count === 1 ? "estado" : "estados"}
            </span>
          </li>
        ))}
        <li className="pt-1 text-xs text-muted-foreground">
          Vence quem tem mais votos no país, e não em mais estados.
        </li>
      </ul>
    </div>
  );
}
