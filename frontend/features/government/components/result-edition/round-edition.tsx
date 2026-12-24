import { PartyMark, PersonMark } from "@/shared/components/party-mark";
import { StackedBar } from "@/shared/components/stacked-bar";
import { MetricHint } from "@/shared/components/metric-hint";
import { Badge } from "@/shared/components/ui/badge";
import { useAuth } from "@/shared/hooks/useAuth";
import { partyColor } from "@/shared/lib/party-colors";
import { displayMoney, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import type { ElectionMap, ElectionPanel, ElectionRound } from "@/types";
import { useElectionMap } from "../../hooks/queries/useElectionMap";
import { NOT_VOTED } from "../../lib/election-metrics";
import { placesOf, votesInMillions } from "../../lib/map-lenses";
import { firstRoundLine, partyStates, runoffLine } from "../../lib/result-edition";
import { RUNOFF_MAJORITY, firstRoundBefore } from "../../lib/runoff";
import { CongressSummary } from "./congress-summary";
import { EditionMap } from "./edition-map";
import { EditionLink, EditionSection } from "./edition-section";
import { RoundAgenda } from "./round-agenda";
import { VoteSheet } from "./vote-sheet";

type RoundEditionProps = { result: ElectionRound; panel: ElectionPanel; onClose: () => void };

/** O corpo da edição de um turno: o placar e o mapa em cima, o que vem a seguir embaixo. */
export function RoundEdition({ result, panel, onClose }: RoundEditionProps) {
  const { data, isPending, isFetching, refetch } = useElectionMap();
  // O mapa guarda o último turno apurado: só o deste resultado o ilustra
  const map = data?.result?.round === result.round && data.result.date === result.date ? data : null;

  return (
    <>
      <div className="grid grid-cols-[minmax(0,1fr)_424px] gap-8 px-7 pb-3.5">
        <EditionSection
          title="Votos válidos no país"
          action={
            <EditionLink to="/election" onClose={onClose}>
              {result.round === 1 ? "Página da eleição" : "Ver por grupo"}
            </EditionLink>
          }
        >
          <Scoreboard result={result} />
          {result.round === 2 && <Electorate result={result} />}
          <MyParty result={result} panel={panel} map={map} />
        </EditionSection>
        <div className="border-l border-paper-border pl-7">
          <EditionMap
            result={result}
            map={map}
            loading={isPending || isFetching}
            onRetry={() => void refetch()}
            onClose={onClose}
          />
        </div>
      </div>

      <div
        className={
          result.round === 1
            ? "mx-7 grid grid-cols-[minmax(0,1fr)_424px] gap-8 border-t border-foreground pt-3 pb-3.5 short:pb-2.5"
            : "mx-7 border-t border-foreground pt-3 pb-3.5 short:pb-2.5"
        }
      >
        <RoundAgenda result={result} panel={panel} />
        {result.round === 1 && (
          <div className="pl-7">
            <CongressSummary date={result.date} />
          </div>
        )}
      </div>
    </>
  );
}

/** Os partidos do turno pela fatia dos votos válidos; no 2º turno, só os finalistas. */
function Scoreboard({ result }: { result: ElectionRound }) {
  const { user } = useAuth();
  const rows = result.parties
    .filter((party) => result.round === 1 || result.finalists.includes(party.party_id))
    .sort((a, b) => Number(b.share) - Number(a.share) || a.party_id - b.party_id)
    .map((party, index) => {
      const name = party.candidate?.name ?? party.name;
      return {
        key: party.party_id,
        share: Number(party.share),
        fill: partyColor(party),
        value: displayPercent(party.share, 1),
        who: (
          <span className="flex min-w-0 items-center gap-2">
            <PartyMark abbr={party.abbr} color={party.color} />
            {party.candidate && <PersonMark person={party.candidate} />}
            <span className={index < 2 ? "truncate font-semibold" : "truncate"} title={name}>
              {name}
            </span>
            {party.candidate?.nickname != null && party.candidate.nickname === user?.nickname && (
              <span className="shrink-0 text-muted-foreground">(você)</span>
            )}
            {party.party_id === result.winner ? (
              <Badge variant="success" size="sm">
                Eleito
              </Badge>
            ) : (
              result.winner === null &&
              result.finalists.includes(party.party_id) && (
                <Badge variant="info" size="sm">
                  2º turno
                </Badge>
              )
            )}
          </span>
        ),
      };
    });

  return <VoteSheet rows={rows} who="candidate" mark={{ at: RUNOFF_MAJORITY, label: "50% dos votos válidos elege" }} />;
}

/** O 2º turno sobre o eleitorado todo, com quem não votou, e as doações entre os turnos. */
function Electorate({ result }: { result: ElectionRound }) {
  const finalists = result.parties
    .filter((party) => result.finalists.includes(party.party_id))
    .sort((a, b) => Number(b.share) - Number(a.share) || a.party_id - b.party_id);
  const donations = result.donations.filter((entry) => Number(entry.amount) > 0);

  return (
    <div className="mt-3.5 grid gap-2">
      <span className="inline-flex items-center gap-1 text-sm font-semibold">
        Do eleitorado todo
        <MetricHint metric={NOT_VOTED} />
      </span>
      <StackedBar
        size="lg"
        segments={[
          ...finalists.map((party) => ({
            key: String(party.party_id),
            fraction: Number(party.points) / 100,
            fill: partyColor(party),
          })),
          { key: "not-voted", fraction: Number(result.not_voted) / 100, color: "bg-faint-foreground/40" },
        ]}
      />
      <span className="text-[13px] text-muted-foreground">
        {finalists.map((party) => `${party.abbr} ${displayNumber(party.points, 1)}%`).join(" · ")} · não votaram{" "}
        {displayNumber(result.not_voted, 1)}%, os que seguiam indecisos no dia.
      </span>
      {donations.length > 0 && (
        <span className="text-[13px] text-muted-foreground">
          Doações entre os turnos:{" "}
          {donations
            .map((entry) => {
              const party = result.parties.find((row) => row.party_id === entry.party_id);
              return `${party?.abbr} ${displayMoney(entry.amount)}`;
            })
            .join(" · ")}
        </span>
      )}
    </div>
  );
}

type MyPartyProps = { result: ElectionRound; panel: ElectionPanel; map: ElectionMap | null };

/** Como o partido de quem vê se saiu no turno. */
function MyParty({ result, panel, map }: MyPartyProps) {
  const { user } = useAuth();
  const party = panel.parties.find((item) => item.id === panel.my_party?.party_id);
  const own = result.parties.find((row) => row.party_id === party?.id);
  if (!party) return null;

  const electorate = map ? placesOf(map, "state").reduce((sum, place) => sum + place.electorate, 0) : null;
  const millions = own && electorate !== null ? votesInMillions(Number(own.points), electorate) : null;

  if (result.round === 1) {
    if (!own) return null;
    const states = map ? partyStates(map, party.id) : null;
    const line = firstRoundLine({
      share: own.share,
      millions,
      out: result.winner === null && !result.finalists.includes(party.id),
      best: states?.best ?? null,
      worst: states?.worst ?? null,
    });
    return (
      <MineRow abbr={party.abbr} color={party.color}>
        <b>{line.lead}</b>
        {line.rest}
      </MineRow>
    );
  }

  const line = runoffLine({
    result,
    first: firstRoundBefore(panel.results, result),
    partyId: party.id,
    isFounder: panel.my_party?.is_founder ?? false,
    nickname: user?.nickname,
    millions,
  });
  return line ? (
    <MineRow abbr={party.abbr} color={party.color}>
      {line}
    </MineRow>
  ) : null;
}

function MineRow({ abbr, color, children }: { abbr: string; color: string | null; children: React.ReactNode }) {
  return (
    <p className="mt-3.5 flex items-start gap-2 text-[13px] short:mt-2">
      <PartyMark abbr={abbr} color={color} />
      <span>{children}</span>
    </p>
  );
}
